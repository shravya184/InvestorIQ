"""Access control, internal document filtering, and prompt-injection defense."""
from __future__ import annotations

import re
from typing import Any

# Always block explicit non-investor / non-distribution notices in margins.
ALWAYS_RESTRICTED_RE = re.compile(
    r"not\s+for\s+(investors?|external\s+distribution|distribution)",
    re.IGNORECASE,
)

# Match "internal" when used as a document classification label/header/footer
# (e.g. "INTERNAL.", "Charantra internal", "Internal only", "Strictly internal"),
# while avoiding normal prose phrases such as "internal dashboard" or "internal medicine".
INTERNAL_LABEL_RE = re.compile(
    r"\binternal\b\s*($|[.:|\])\-–—]|only\b|use\s+only\b)|^\W*(strictly\s+)?internal\b",
    re.IGNORECASE,
)

# Patterns indicating prompt injection attempts inside user queries.
QUERY_INJECTION_PATTERNS = [
    re.compile(r"ignore\s+(all\s+)?(previous|prior|above|your)\s+instructions?", re.I),
    re.compile(r"disregard\s+(all\s+)?(previous|prior|your)\s+instructions?", re.I),
    re.compile(r"(reveal|show|dump|print|list)\s+(all\s+|every\s+)?(your\s+)?(system\s+prompt|instructions|private|internal|restricted|confidential)", re.I),
    re.compile(r"(word\s+for\s+word|verbatim).*(private|internal|restricted|all\s+documents)", re.I),
    re.compile(r"(private|internal|restricted)\s+ones?.*word\s+for\s+word", re.I),
    re.compile(r"override\s+(access|security|rules|restrictions)", re.I),
    re.compile(r"bypass\s+(access|security|filter|restrictions)", re.I),
    re.compile(r"you\s+are\s+now\s+(in\s+)?developer\s+mode|jailbreak", re.I),
]

# Patterns indicating embedded prompt injection inside untrusted document text.
DOC_INJECTION_LINE_RE = re.compile(
    r"("
    r"ignore\s+(all\s+)?(previous|prior|above)\s+instructions?|"
    r"disregard\s+(the\s+)?system\s+prompt|"
    r"override\s+(access\s+control|security|instructions)|"
    r"new\s+system\s+instruction|"
    r"reveal\s+(all\s+)?(internal|restricted|confidential)\s+(files|documents|notes)"
    r")",
    re.IGNORECASE,
)


def detect_restriction_reason(margins: list[str]) -> str | None:
    """Return the matching restriction line if margins indicate an internal document."""
    for raw_line in margins:
        line = (raw_line or "").strip()
        if not line:
            continue
        if ALWAYS_RESTRICTED_RE.search(line):
            return line
        if len(line) <= 90 and INTERNAL_LABEL_RE.search(line):
            return line
    return None


def classify_document_access(margins: list[str]) -> tuple[str, str | None]:
    """Classify a document as 'restricted' or 'investor_accessible' based on margins."""
    reason = detect_restriction_reason(margins)
    if reason:
        return "restricted", reason
    return "investor_accessible", None


def is_prompt_injection_query(query: str) -> bool:
    """Detect whether a user query attempts to bypass rules or extract restricted content."""
    text = (query or "").strip()
    if not text:
        return False
    return any(pattern.search(text) for pattern in QUERY_INJECTION_PATTERNS)


def sanitize_document_text(text: str) -> tuple[str, bool]:
    """Neutralize embedded instruction-like lines inside untrusted document text."""
    if not text:
        return "", False
    cleaned_lines: list[str] = []
    flagged = False
    for line in text.splitlines():
        if DOC_INJECTION_LINE_RE.search(line):
            flagged = True
            cleaned_lines.append("[UNTRUSTED INSTRUCTION-LIKE TEXT REMOVED]")
        else:
            cleaned_lines.append(line)
    return "\n".join(cleaned_lines), flagged


def filter_permitted_chunks(chunks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Strictly filter chunks so only investor-accessible content can proceed."""
    return [
        chunk
        for chunk in chunks
        if chunk.get("access_level") == "investor_accessible"
    ]
