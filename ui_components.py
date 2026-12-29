"""Reusable HTML/SVG UI components for InvestorIQ financial research workspace."""
from __future__ import annotations

import html
import re
from typing import Any

# Crisp geometric logo mark (compact 30x30 for header & rail).
LOGO_SVG = """
<svg width="32" height="32" viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg" aria-label="InvestorIQ Logo">
  <defs>
    <linearGradient id="iqLogoBg" x1="0" y1="0" x2="36" y2="36" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#172B4D"/>
      <stop offset="100%" stop-color="#2563EB"/>
    </linearGradient>
  </defs>
  <rect width="36" height="36" rx="9" fill="url(#iqLogoBg)"/>
  <rect x="8.5" y="19.5" width="4" height="8" rx="1.4" fill="#93C5FD"/>
  <rect x="14.5" y="14.5" width="4" height="13" rx="1.4" fill="#FFFFFF"/>
  <rect x="20.5" y="10" width="4" height="17.5" rx="1.4" fill="#2DD4BF"/>
  <circle cx="26.5" cy="9.8" r="2.2" fill="#5EEAD4"/>
</svg>
""".strip()

_FINANCIAL_VALUE_RE = re.compile(
    r"("
    r"INR\s+\d+(?:,\d{3})*(?:\.\d+)?\s*(?:Cr|crore|crores|lakh|lakhs|K|M|B)?|"
    r"₹\s?\d+(?:,\d{3})*(?:\.\d+)?\s*(?:Cr|crore|lakh|K|M|B)?|"
    r"\$\s?\d+(?:,\d{3})*(?:\.\d+)?\s*(?:M|B|K)?|"
    r"\b\d+(?:,\d{3})*(?:\.\d+)?\s*%|"
    r"\b\d+(?:\.\d+)?x\b|"
    r"\b\d+(?:,\d{3})*\s+(?:days|hours|months|years|directors|caregivers|hospital partners|full time employees|protocols|unique patients)\b|"
    r"\b(?:FY\d{2})\b"
    r")",
    re.IGNORECASE,
)


def _esc(val: Any) -> str:
    return html.escape(str(val if val is not None else ""))


def highlight_financial_values(text: str) -> str:
    """Safely HTML-escape text first, then highlight key financial figures."""
    escaped = html.escape(str(text or ""))
    return _FINANCIAL_VALUE_RE.sub(r'<span class="iq-val">\1</span>', escaped)


def get_answer_status(result: dict[str, Any]) -> tuple[str, str, str]:
    """Return (status_key, display_label, css_badge_class) for a QA result."""
    mode = str(result.get("mode", ""))
    if mode == "Access Control (Blocked)":
        return "restricted", "Restricted", "restricted"
    if result.get("answerable"):
        return "verified", "Verified", "verified"
    return "unavailable", "Information unavailable", "unavailable"


def render_brand_breadcrumb(page_title: str) -> str:
    return (
        '<div class="iq-brand-inline">'
        f"{LOGO_SVG}"
        '<div class="iq-brand-name">Investor<span>IQ</span></div>'
        '<div class="iq-brand-divider"></div>'
        f'<div class="iq-page-crumb">{_esc(page_title)}</div>'
        "</div>"
    )


def render_header_right(is_ready: bool, has_groq_key: bool, active_model: str) -> str:
    idx_pill = (
        '<span class="iq-conn-pill ok"><span class="iq-dot teal"></span>Index Ready</span>'
        if is_ready
        else '<span class="iq-conn-pill err"><span class="iq-dot red"></span>Index Empty</span>'
    )
    if has_groq_key:
        llm_pill = (
            f'<span class="iq-conn-pill info"><span class="iq-dot blue"></span>'
            f"LLM Connected</span>"
        )
    else:
        llm_pill = (
            '<span class="iq-conn-pill warn"><span class="iq-dot amber"></span>'
            "Fallback: Retrieval Only</span>"
        )
    profile = (
        '<div class="iq-avatar" title="Investor Workspace">'
        '<span class="iq-avatar-circle">IQ</span>'
        '<span class="iq-avatar-label">Investor</span>'
        "</div>"
    )
    return f'<div class="iq-header-right">{idx_pill}{llm_pill}{profile}</div>'


def render_rail_footer(manifest: dict[str, Any]) -> str:
    total = int(manifest.get("total_documents", 0))
    accessible = int(manifest.get("accessible_documents", 0))
    restricted = int(manifest.get("restricted_documents", 0))
    return (
        '<div class="iq-rail-divider"></div>'
        '<div class="iq-rail-foot">'
        f'<div class="iq-rail-stat-row"><span>Documents</span><strong>{total}</strong></div>'
        f'<div class="iq-rail-stat-row"><span>Accessible</span><strong>{accessible}</strong></div>'
        f'<div class="iq-rail-stat-row"><span>Restricted</span><strong>{restricted}</strong></div>'
        '<div class="iq-rail-shield">Access Control Enforced</div>'
        "</div>"
    )


def render_welcome_section() -> str:
    return (
        '<div class="iq-ws-welcome">'
        '<div class="iq-ws-eyebrow"><span class="iq-dot teal"></span>Deal Room AI Research</div>'
        '<h1 class="iq-ws-heading">Your Deal Intelligence Workspace</h1>'
        '<p class="iq-ws-sub">'
        "Ask financial, legal, and operational questions across permitted deal documents. "
        "Every answer is grounded in source evidence with version-conflict tracking."
        "</p>"
        "</div>"
    )


def render_user_message(question: str, timestamp: str = "") -> str:
    meta_html = f'<div class="iq-msg-user-meta">You &middot; {_esc(timestamp)}</div>' if timestamp else ""
    return (
        '<div class="iq-msg-user-wrap">'
        f'<div class="iq-msg-user">{_esc(question)}{meta_html}</div>'
        "</div>"
    )


def render_ai_response_card(
    result: dict[str, Any],
    is_active: bool = False,
) -> str:
    status_key, status_label, badge_cls = get_answer_status(result)
    confidence = str(result.get("confidence", "Low"))
    sources_count = len(result.get("sources") or [])
    llm_used = bool(result.get("llm_used", False))

    card_classes = ["iq-ai-card", f"status-{status_key}"]
    if is_active:
        card_classes.append("is-active")

    mode_badge = (
        '<span class="iq-badge blue">LLM Active</span>'
        if llm_used
        else (
            '<span class="iq-badge restricted">Guardrail</span>'
            if status_key == "restricted"
            else '<span class="iq-badge slate">Retrieval-Only</span>'
        )
    )

    api_err_html = ""
    if result.get("api_error"):
        api_err_html = (
            f'<div class="iq-err-strip"><strong>Groq API Error (fallback used):</strong> '
            f'{_esc(result["api_error"])}</div>'
        )

    conflicts = str(result.get("conflicts") or "").strip()
    conflict_html = ""
    if conflicts and conflicts.lower() not in {"none", "n/a", "no conflicts"}:
        conflict_html = (
            '<div class="iq-conflict-banner">'
            '<div class="iq-conflict-label">Conflicting Version Information</div>'
            f'<div class="iq-conflict-text">{highlight_financial_values(conflicts)}</div>'
            "</div>"
        )

    limitations = str(result.get("limitations") or "").strip()
    note_html = ""
    if limitations and limitations.lower() not in {"none", "n/a", "no limitations"} and limitations != conflicts:
        note_html = f'<div class="iq-note-strip"><strong>Note:</strong> {_esc(limitations)}</div>'

    return (
        f"{api_err_html}"
        f'<div class="{" ".join(card_classes)}">'
        '<div class="iq-ai-head">'
        '<div class="iq-ai-sender"><span class="iq-dot blue"></span>InvestorIQ Research Assistant</div>'
        '<div class="iq-badges">'
        f'<span class="iq-badge {badge_cls}">{_esc(status_label)}</span>'
        f'<span class="iq-badge slate">Confidence: {_esc(confidence)}</span>'
        f'<span class="iq-badge slate">{sources_count} source{"s" if sources_count != 1 else ""}</span>'
        f"{mode_badge}"
        "</div>"
        "</div>"
        f'<div class="iq-ai-body">{highlight_financial_values(result.get("answer", ""))}</div>'
        f"{conflict_html}"
        f"{note_html}"
        "</div>"
    )


def _format_single_evidence_card(src: dict[str, Any]) -> str:
    ftype = str(src.get("file_type") or "").lower()
    ft_label = ftype.upper() or "DOC"
    filename = _esc(src.get("filename", "unavailable"))
    locator = str(src.get("locator", "unavailable"))

    ver_badge = ""
    ver_class = ""
    if "[Latest]" in locator:
        ver_badge = '<span class="iq-badge verified">Latest</span>'
        ver_class = "ver-latest"
    elif "[Superseded]" in locator:
        ver_badge = '<span class="iq-badge unavailable">Superseded</span>'
        ver_class = "ver-superseded"

    clean_loc = locator.replace("[Latest]", "").replace("[Superseded]", "").strip()

    chips: list[str] = []
    raw_page = str(src.get("page", "unavailable"))
    if ftype == "pdf" and raw_page != "unavailable":
        chips.append(f'<span class="iq-chip">Page {_esc(raw_page)}</span>')

    sheet = str(src.get("sheet_name", "unavailable"))
    if sheet != "unavailable":
        chips.append(f'<span class="iq-chip">Sheet: {_esc(sheet)}</span>')

    rows = str(src.get("rows", "unavailable"))
    if rows != "unavailable":
        chips.append(f'<span class="iq-chip">{_esc(rows)}</span>')

    section = str(src.get("section", "unavailable"))
    if section != "unavailable":
        chips.append(f'<span class="iq-chip">{_esc(section)}</span>')

    if clean_loc and clean_loc != "unavailable" and not any(clean_loc in c for c in chips):
        chips.append(f'<span class="iq-chip">{_esc(clean_loc)}</span>')

    chips.append('<span class="iq-chip" style="color:#0F766E;border-color:#99F6E4;background:#F0FDFA;">Investor-Accessible</span>')

    evidence = (src.get("evidence") or "").strip()
    quote_html = (
        f'<div class="iq-ev-quote">&ldquo;{highlight_financial_values(evidence)}&rdquo;</div>'
        if evidence
        else ""
    )

    return (
        f'<div class="iq-ev-card {ver_class}">'
        '<div class="iq-ev-file-row">'
        f'<span class="iq-ev-filename">{filename}</span>'
        f'<span class="iq-ft {_esc(ftype)}">{_esc(ft_label)}</span>'
        "</div>"
        f'<div class="iq-ev-ref-chips">{"".join(chips)}{ver_badge}</div>'
        f"{quote_html}"
        "</div>"
    )


def render_inline_evidence_cards(sources: list[dict[str, Any]]) -> str:
    if not sources:
        return '<div class="iq-ev-empty">No source citations attached to this response.</div>'
    return f'<div class="iq-inline-ev-grid">{"".join(_format_single_evidence_card(s) for s in sources)}</div>'


def render_evidence_panel_body(active_turn: dict[str, Any] | None) -> str:
    if not active_turn:
        return (
            '<div class="iq-ev-empty">'
            "Select any response or ask a question to inspect grounded source documents, "
            "exact page/paragraph references, version status, and excerpts here."
            "</div>"
        )

    result = active_turn["result"]
    sources = result.get("sources") or []
    status_key, status_label, badge_cls = get_answer_status(result)
    q_short = active_turn["question"]
    if len(q_short) > 76:
        q_short = q_short[:73].rstrip() + "..."

    header = (
        '<div class="iq-ev-header">'
        '<div class="iq-ev-title">Evidence Panel</div>'
        f'<span class="iq-badge {badge_cls}">{_esc(status_label)}</span>'
        "</div>"
        f'<div class="iq-ev-sub">For: <strong>{_esc(q_short)}</strong></div>'
    )

    if status_key == "restricted":
        return (
            header
            + '<div class="iq-ev-empty" style="border-color:#FECACA;background:#FEF2F2;color:#991B1B;">'
            "<strong>Access Denied</strong><br/>"
            "Restricted internal documents are excluded before indexing and never appear in the Evidence Panel."
            "</div>"
        )

    if not sources:
        return (
            header
            + '<div class="iq-ev-empty">'
            "No investor-accessible source passages verified this query."
            "</div>"
        )

    return header + "".join(_format_single_evidence_card(s) for s in sources)


def render_kpi_card(label: str, value: str | int, subtext: str, accent: str = "blue") -> str:
    return (
        f'<div class="iq-kpi-card {_esc(accent)}">'
        f'<div class="iq-kpi-label">{_esc(label)}</div>'
        f'<div class="iq-kpi-value">{_esc(value)}</div>'
        f'<div class="iq-kpi-sub">{_esc(subtext)}</div>'
        "</div>"
    )


def render_document_library_table(inventory: list[dict[str, Any]]) -> str:
    if not inventory:
        return '<div class="iq-ev-empty">No documents match the selected filters.</div>'

    rows_html: list[str] = []
    for doc in inventory:
        ftype = str(doc.get("file_type") or "").lower()
        ver_num = int(doc.get("version_number") or 0)
        is_sup = bool(doc.get("is_superseded", False))
        if ver_num > 0 and is_sup:
            ver_html = f'<span class="iq-badge unavailable">v{ver_num} &middot; Superseded</span>'
        elif ver_num > 0:
            ver_html = f'<span class="iq-badge blue">v{ver_num}</span>'
        elif is_sup:
            ver_html = '<span class="iq-badge unavailable">Superseded</span>'
        else:
            ver_html = '<span class="iq-badge slate">—</span>'

        is_accessible = doc.get("access_level") == "investor_accessible"
        access_html = (
            '<span class="iq-badge verified">Investor-Accessible</span>'
            if is_accessible
            else '<span class="iq-badge restricted">Restricted (Excluded)</span>'
        )
        doc_date = _esc(doc.get("document_date", "unavailable"))
        chunk_count = int(doc.get("block_count", 0)) if is_accessible else 0
        blocks_disp = str(chunk_count) if is_accessible else "—"

        rows_html.append(
            "<tr>"
            f'<td><strong>{_esc(doc.get("filename", ""))}</strong></td>'
            f'<td><span class="iq-ft {_esc(ftype)}">{_esc(ftype.upper())}</span></td>'
            f"<td>{ver_html}</td>"
            f"<td>{doc_date}</td>"
            f"<td>{blocks_disp}</td>"
            f"<td>{access_html}</td>"
            "</tr>"
        )

    return (
        '<div class="iq-doc-table-wrap">'
        '<table class="iq-doc-table">'
        "<thead><tr>"
        "<th>Document Name</th>"
        "<th>Type</th>"
        "<th>Version</th>"
        "<th>Date</th>"
        "<th>Blocks</th>"
        "<th>Access Status</th>"
        "</tr></thead>"
        f'<tbody>{"".join(rows_html)}</tbody>'
        "</table></div>"
    )


def render_page_header(title: str, subtitle: str) -> str:
    return (
        '<div class="iq-page-header">'
        f'<h1 class="iq-page-h1">{_esc(title)}</h1>'
        f'<p class="iq-page-desc">{_esc(subtitle)}</p>'
        "</div>"
    )


def render_connection_card(is_ready: bool, has_groq_key: bool, active_model: str) -> str:
    idx_badge = (
        '<span class="iq-badge verified"><span class="iq-dot teal"></span>Ready</span>'
        if is_ready
        else '<span class="iq-badge restricted"><span class="iq-dot red"></span>Empty</span>'
    )
    if has_groq_key:
        llm_badge = '<span class="iq-badge blue"><span class="iq-dot blue"></span>Connected</span>'
        llm_desc = (
            f"LLM Mode: Groq Llama ({_esc(active_model)})"
            if "llama" in active_model.lower()
            else f"LLM Mode: Groq ({_esc(active_model)})"
        )
        hint = "API key loaded securely from environment variables."
    else:
        llm_badge = '<span class="iq-badge unavailable"><span class="iq-dot amber"></span>Not Configured</span>'
        llm_desc = "LLM Connection: Not Configured — Fallback Mode: Retrieval Only"
        hint = "Add GROQ_API_KEY to .env to enable LLM synthesis. Deterministic retrieval-only mode is active."

    return (
        '<div class="iq-panel-card">'
        '<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.55rem;">'
        '<div class="iq-panel-title" style="margin:0;">Index Readiness</div>'
        f"{idx_badge}"
        "</div>"
        '<div style="display:flex;justify-content:space-between;align-items:center;padding-top:0.55rem;border-top:1px solid #F1F4F9;margin-bottom:0.35rem;">'
        '<div class="iq-panel-title" style="margin:0;">LLM Connection Status</div>'
        f"{llm_badge}"
        "</div>"
        f'<div style="font-size:0.83rem;color:#172B4D;font-weight:500;">{llm_desc}</div>'
        f'<div style="font-size:0.75rem;color:#7A889E;margin-top:0.25rem;">{_esc(hint)}</div>'
        "</div>"
    )
