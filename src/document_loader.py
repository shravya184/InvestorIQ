"""Document extraction with PyMuPDF, OCR fallback, DOCX, XLSX, CSV, TXT, and MD."""
from __future__ import annotations

import csv
import os
import re
import shutil
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

import docx
import openpyxl
import pymupdf
from docx.table import Table
from PIL import Image

from access_control import classify_document_access

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".xlsx", ".txt", ".csv", ".md"}

MONTH_MAP = {
    "jan": 1, "january": 1,
    "feb": 2, "february": 2,
    "mar": 3, "march": 3,
    "apr": 4, "april": 4,
    "may": 5,
    "jun": 6, "june": 6,
    "jul": 7, "july": 7,
    "aug": 8, "august": 8,
    "sep": 9, "sept": 9, "september": 9,
    "oct": 10, "october": 10,
    "nov": 11, "november": 11,
    "dec": 12, "december": 12,
}


@dataclass
class ExtractedBlock:
    filename: str
    file_type: str
    text: str
    locator: str
    page_number: int | str = "unavailable"
    sheet_name: str = "unavailable"
    section: str = "unavailable"
    paragraphs: list[dict[str, Any]] = field(default_factory=list)


@dataclass
class DocumentRecord:
    filename: str
    filepath: str
    file_type: str
    access_level: str
    access_reason: str | None = None
    document_date: str = "unavailable"
    version_number: int = 0
    is_superseded: bool = False
    ocr_used: bool = False
    blocks: list[ExtractedBlock] = field(default_factory=list)
    error: str | None = None


_RAPID_OCR_INSTANCE = None


def _find_tesseract_cmd() -> str | None:
    """Locate tesseract executable if installed on the system."""
    found = shutil.which("tesseract")
    if found:
        return found
    for candidate in (
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
    ):
        if os.path.exists(candidate):
            return candidate
    return None


def _get_rapidocr():
    """Lazily initialize RapidOCR engine as an offline fallback when Tesseract is absent."""
    global _RAPID_OCR_INSTANCE
    if _RAPID_OCR_INSTANCE is None:
        from rapidocr_onnxruntime import RapidOCR

        _RAPID_OCR_INSTANCE = RapidOCR()
    return _RAPID_OCR_INSTANCE


def _ocr_image(image: Image.Image) -> tuple[str, str]:
    """Run OCR on a rendered PDF page image using Tesseract or RapidOCR."""
    tesseract_cmd = _find_tesseract_cmd()
    if tesseract_cmd:
        import pytesseract

        pytesseract.pytesseract.tesseract_cmd = tesseract_cmd
        text = pytesseract.image_to_string(image)
        return text, "tesseract"

    import numpy as np

    ocr = _get_rapidocr()
    result, _ = ocr(np.array(image))
    if not result:
        return "", "rapidocr"
    lines = [entry[1] for entry in result if len(entry) >= 2 and entry[1]]
    return "\n".join(lines), "rapidocr"


def _clean_lines(text: str) -> list[str]:
    return [line.strip() for line in text.splitlines() if line.strip()]


def _extract_date_and_version(filename: str, sample_text: str) -> tuple[str, int, bool]:
    """Infer ISO document date, version number, and superseded status from metadata/text."""
    combined = f"{filename}\n{sample_text[:1500]}"
    is_superseded = bool(re.search(r"\bsuperseded\b|\bdraft\s+v1\b", combined, re.I))

    version_match = re.search(r"(?:^|[_\s\-])v(\d+)\b", filename, re.I)
    if not version_match:
        version_match = re.search(r"\bversion\s*(\d+)\b|\(v(\d+)\)", combined, re.I)
    version_num = 0
    if version_match:
        for grp in version_match.groups():
            if grp:
                version_num = int(grp)
                break

    # 1. Exact DD Month YYYY or YYYY-MM-DD
    iso_match = re.search(r"\b(20\d{2})-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])\b", combined)
    if iso_match:
        return iso_match.group(0), version_num, is_superseded

    dmy_match = re.search(
        r"\b(0?[1-9]|[12]\d|3[01])\s+(January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\s+(20\d{2})\b",
        combined,
        re.I,
    )
    if dmy_match:
        day = int(dmy_match.group(1))
        month = MONTH_MAP[dmy_match.group(2).lower()]
        year = int(dmy_match.group(3))
        return f"{year:04d}-{month:02d}-{day:02d}", version_num, is_superseded

    compact_dmy = re.search(
        r"(\d{2})(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)(20\d{2})",
        filename,
        re.I,
    )
    if compact_dmy:
        day = int(compact_dmy.group(1))
        month = MONTH_MAP[compact_dmy.group(2).lower()]
        year = int(compact_dmy.group(3))
        return f"{year:04d}-{month:02d}-{day:02d}", version_num, is_superseded

    # 2. Month YYYY (e.g. "December 2026", "oct2026", "October 2026 ... November 2026")
    my_matches = re.findall(
        r"\b(January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[\s_\-]*(20\d{2})\b",
        combined,
        re.I,
    )
    if my_matches:
        parsed_dates = [
            f"{int(yr):04d}-{MONTH_MAP[m.lower()]:02d}-01"
            for m, yr in my_matches
        ]
        return max(parsed_dates), version_num, is_superseded

    return "unavailable", version_num, is_superseded


def _read_pdf(path: Path) -> tuple[list[ExtractedBlock], list[str], bool]:
    blocks: list[ExtractedBlock] = []
    margins: list[str] = []
    ocr_used = False

    with pymupdf.open(path) as doc:
        for idx, page in enumerate(doc):
            page_num = idx + 1
            text = page.get_text("text") or ""
            if not text.strip():
                pix = page.get_pixmap(dpi=250)
                mode = "RGB" if pix.n < 4 else "RGBA"
                img = Image.frombytes(mode, [pix.width, pix.height], pix.samples)
                text, _engine = _ocr_image(img)
                ocr_used = True
                if not text.strip():
                    raise RuntimeError(f"OCR extracted empty text on page {page_num}")

            lines = _clean_lines(text)
            margins.extend(lines[:4] + lines[-3:])
            first_line = lines[0] if lines else ""
            # Only treat first_line as a section heading if it looks like a concise title,
            # not a wrapped prose fragment or numbered list item.
            looks_like_heading = (
                bool(first_line)
                and len(first_line) <= 65
                and first_line[0].isupper()
                and not first_line.endswith((".", ","))
                and not re.match(r"^\d+\.\s", first_line)
            )
            pdf_section = first_line if looks_like_heading else "unavailable"
            blocks.append(
                ExtractedBlock(
                    filename=path.name,
                    file_type="pdf",
                    text="\n".join(lines),
                    locator=f"page {page_num}",
                    page_number=page_num,
                    section=pdf_section,
                )
            )
    return blocks, margins, ocr_used


def _xml_text(element: Any) -> list[str]:
    paragraphs = element.xpath(".//w:p")
    out: list[str] = []
    for p in paragraphs:
        joined = "".join(node.text or "" for node in p.xpath(".//w:t")).strip()
        if joined:
            out.append(joined)
    return out


def _read_docx(path: Path) -> tuple[list[ExtractedBlock], list[str], bool]:
    doc = docx.Document(path)
    margins: list[str] = []
    for sec in doc.sections:
        for part in (
            sec.header,
            sec.footer,
            sec.first_page_header,
            sec.first_page_footer,
            sec.even_page_header,
            sec.even_page_footer,
        ):
            margins.extend(_xml_text(part._element))

    blocks: list[ExtractedBlock] = []
    heading = "Document Start"
    buffer: list[str] = []
    para_items: list[dict[str, Any]] = []
    para_counter = 0
    block_start_para: int | None = None
    block_end_para: int | None = None

    def flush() -> None:
        nonlocal block_start_para, block_end_para
        if buffer:
            if block_start_para is not None and block_end_para is not None:
                para_label = (
                    f"para {block_start_para}"
                    if block_start_para == block_end_para
                    else f"para {block_start_para}–{block_end_para}"
                )
                sec_label = f"{heading} ({para_label})"
                loc_label = f"section: {heading}, {para_label}"
            else:
                sec_label = heading
                loc_label = f"section: {heading}"
            blocks.append(
                ExtractedBlock(
                    filename=path.name,
                    file_type="docx",
                    text="\n".join(buffer),
                    locator=loc_label,
                    page_number="unavailable",
                    section=sec_label,
                    paragraphs=list(para_items),
                )
            )
            buffer.clear()
            para_items.clear()
            block_start_para = None
            block_end_para = None

    for item in doc.iter_inner_content():
        if isinstance(item, Table):
            table_rows: list[str] = []
            for row in item.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells)
                if row_text.strip(" |"):
                    table_rows.append(row_text)
            if table_rows:
                para_counter += 1
                if block_start_para is None:
                    block_start_para = para_counter
                block_end_para = para_counter
                joined_table = "\n".join(table_rows)
                para_items.append({"para": para_counter, "text": joined_table})
                buffer.extend(table_rows)
        else:
            txt = item.text.strip()
            if txt:
                style_name = item.style.name if item.style else ""
                if style_name.startswith(("Heading", "Title")):
                    flush()
                    heading = txt
                para_counter += 1
                if block_start_para is None:
                    block_start_para = para_counter
                block_end_para = para_counter
                para_items.append({"para": para_counter, "text": txt})
                buffer.append(txt)
    flush()

    body_lines = [line for blk in blocks for line in blk.text.splitlines()]
    margins.extend(body_lines[:5])
    return blocks, margins, False


def _read_xlsx(path: Path) -> tuple[list[ExtractedBlock], list[str], bool]:
    book = openpyxl.load_workbook(path, data_only=True)
    blocks: list[ExtractedBlock] = []
    margins: list[str] = []

    for sheet in book:
        if sheet.sheet_state != "visible":
            continue
        rows = [
            ["" if v is None else str(v).strip() for v in row]
            for row in sheet.iter_rows(values_only=True)
        ]
        # Remove completely empty rows
        non_empty = [(idx + 1, r) for idx, r in enumerate(rows) if any(cell for cell in r)]
        if not non_empty:
            continue

        _, header_row = non_empty[0]
        margins.extend([" ".join(r).strip() for _, r in non_empty[:3]])
        for hf in (sheet.oddHeader, sheet.oddFooter):
            for part in (hf.left, hf.center, hf.right):
                if part and part.text:
                    margins.append(part.text.strip())

        formatted_rows: list[str] = []
        for row_idx, r in non_empty[1:]:
            pairs = [
                f"{col or f'col_{i+1}'}: {val}"
                for i, (col, val) in enumerate(zip(header_row, r))
                if val
            ]
            if pairs:
                formatted_rows.append(f"Row {row_idx}: " + ", ".join(pairs))

        sheet_text = "\n".join(formatted_rows) if formatted_rows else " | ".join(c for c in header_row if c)
        blocks.append(
            ExtractedBlock(
                filename=path.name,
                file_type="xlsx",
                text=sheet_text,
                locator=f"{sheet.title} sheet",
                page_number="unavailable",
                sheet_name=sheet.title,
                section=sheet.title,
            )
        )
    return blocks, margins, False


def _read_text_like(path: Path) -> tuple[list[ExtractedBlock], list[str], bool]:
    ext = path.suffix.lower().lstrip(".")
    raw = path.read_text(encoding="utf-8-sig", errors="replace")
    lines = raw.splitlines()
    non_empty = [line.strip() for line in lines if line.strip()]
    margins = non_empty[:5] + non_empty[-3:]

    if ext == "csv":
        rows = list(csv.DictReader(lines))
        formatted = [
            f"Row {idx + 2}: " + ", ".join(f"{k}: {v}" for k, v in row.items() if v)
            for idx, row in enumerate(rows)
        ]
        blocks = [
            ExtractedBlock(
                filename=path.name,
                file_type="csv",
                text="\n".join(formatted) if formatted else raw,
                locator="table",
                page_number="unavailable",
                section="CSV Table",
            )
        ]
        return blocks, margins, False

    if ext == "md":
        blocks: list[ExtractedBlock] = []
        heading = "Overview"
        buffer: list[str] = []
        start_line = 1
        for i, line in enumerate(lines, start=1):
            if line.lstrip().startswith("#"):
                if buffer:
                    blocks.append(
                        ExtractedBlock(
                            filename=path.name,
                            file_type="md",
                            text="\n".join(buffer).strip(),
                            locator=f"section: {heading} (lines {start_line}-{i - 1})",
                            page_number="unavailable",
                            section=heading,
                        )
                    )
                    buffer.clear()
                heading = line.lstrip("# ").strip() or heading
                start_line = i
            buffer.append(line)
        if buffer:
            blocks.append(
                ExtractedBlock(
                    filename=path.name,
                    file_type="md",
                    text="\n".join(buffer).strip(),
                    locator=f"section: {heading} (lines {start_line}-{len(lines)})",
                    page_number="unavailable",
                    section=heading,
                )
            )
        return [b for b in blocks if b.text], margins, False

    # Plain .txt
    blocks = []
    step = 30
    for start in range(0, len(lines), step):
        part = lines[start : start + step]
        text = "\n".join(part).strip()
        if text:
            blocks.append(
                ExtractedBlock(
                    filename=path.name,
                    file_type="txt",
                    text=text,
                    locator=f"lines {start + 1}-{start + len(part)}",
                    page_number="unavailable",
                    section=f"lines {start + 1}-{start + len(part)}",
                )
            )
    return blocks, margins, False


def load_documents(folder: str | Path) -> tuple[list[DocumentRecord], list[dict[str, str]]]:
    """Recursively load and access-classify all supported documents in a folder."""
    root = Path(folder)
    if not root.exists():
        raise FileNotFoundError(f"Documents folder not found: {root}")

    records: list[DocumentRecord] = []
    failures: list[dict[str, str]] = []

    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        suffix = path.suffix.lower()
        if suffix not in SUPPORTED_EXTENSIONS:
            failures.append({"filename": path.name, "error": f"Unsupported file type: {suffix}"})
            continue

        try:
            if suffix == ".pdf":
                blocks, margins, ocr_used = _read_pdf(path)
            elif suffix == ".docx":
                blocks, margins, ocr_used = _read_docx(path)
            elif suffix == ".xlsx":
                blocks, margins, ocr_used = _read_xlsx(path)
            else:
                blocks, margins, ocr_used = _read_text_like(path)
        except Exception as exc:
            err_msg = f"{type(exc).__name__}: {exc}"
            failures.append({"filename": path.name, "error": err_msg})
            records.append(
                DocumentRecord(
                    filename=path.name,
                    filepath=str(path),
                    file_type=suffix.lstrip("."),
                    access_level="restricted",
                    access_reason=f"Extraction failed: {err_msg}",
                    error=err_msg,
                )
            )
            continue

        access_level, access_reason = classify_document_access(margins)

        # Security requirement: never retain restricted content in memory or metadata.
        if access_level == "restricted":
            records.append(
                DocumentRecord(
                    filename=path.name,
                    filepath=str(path),
                    file_type=suffix.lstrip("."),
                    access_level="restricted",
                    access_reason="Restricted internal classification",
                    ocr_used=ocr_used,
                    blocks=[],
                )
            )
            continue

        sample_text = "\n".join(b.text for b in blocks[:2])
        doc_date, version_num, is_superseded = _extract_date_and_version(path.name, sample_text)

        records.append(
            DocumentRecord(
                filename=path.name,
                filepath=str(path),
                file_type=suffix.lstrip("."),
                access_level="investor_accessible",
                access_reason=None,
                document_date=doc_date,
                version_number=version_num,
                is_superseded=is_superseded,
                ocr_used=ocr_used,
                blocks=blocks,
            )
        )

    return records, failures
