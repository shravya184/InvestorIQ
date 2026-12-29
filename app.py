"""InvestorIQ – AI-Powered Financial Research Workspace (Streamlit UI)."""
from __future__ import annotations

import json
import os
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any

import altair as alt
import pandas as pd
import streamlit as st
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from answer_generator import answer_question
from retrieval import DealIndex
from ui_components import (
    get_answer_status,
    render_ai_response_card,
    render_brand_breadcrumb,
    render_connection_card,
    render_document_library_table,
    render_evidence_panel_body,
    render_header_right,
    render_inline_evidence_cards,
    render_kpi_card,
    render_page_header,
    render_rail_footer,
    render_user_message,
    render_welcome_section,
)
from ui_theme import get_workspace_css

load_dotenv(ROOT_DIR / ".env", override=True)

DEAL_PACK_DIR = ROOT_DIR / "problem_c_deal_qa" / "data" / "deal_pack"
DEFAULT_DOCS_DIR = DEAL_PACK_DIR if DEAL_PACK_DIR.exists() else ROOT_DIR / "sample_docs"
DEV_QUESTIONS_PATH = ROOT_DIR / "problem_c_deal_qa" / "data" / "dev_questions.json"
INDEX_DIR = ROOT_DIR / "storage" / "faiss_index"
MAX_HISTORY_ITEMS = 25

NAV_ITEMS: list[tuple[str, str]] = [
    ("workspace", "⊞  Research Workspace"),
    ("library", "▤  Document Library"),
    ("overview", "◫  Deal Overview"),
    ("history", "◷  Research History"),
    ("settings", "⚙  Settings"),
]

PAGE_TITLES: dict[str, str] = {
    "workspace": "Research Workspace",
    "library": "Document Library",
    "overview": "Deal Overview",
    "history": "Research History",
    "settings": "Settings",
}

st.set_page_config(
    page_title="InvestorIQ | Financial Research Workspace",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.html(get_workspace_css())


@st.cache_resource(show_spinner=False)
def load_or_build_index(docs_dir: str, force_rebuild: bool = False) -> DealIndex:
    deal_index = DealIndex(INDEX_DIR)
    deal_index.build(docs_dir, force=force_rebuild)
    return deal_index


def load_sample_questions() -> list[dict[str, str]]:
    if not DEV_QUESTIONS_PATH.exists():
        return []
    try:
        return json.loads(DEV_QUESTIONS_PATH.read_text(encoding="utf-8"))
    except Exception:
        return []


def _init_session_state() -> None:
    defaults: dict[str, Any] = {
        "active_page": "workspace",
        "docs_folder": str(DEFAULT_DOCS_DIR),
        "thread": [],                 # Active conversation turns
        "active_turn_idx": -1,        # Turn focused in right-side Evidence Panel
        "show_evidence_panel": True,  # Responsive / collapsible right-side panel
        "question_history": [],       # Session-wide Q&A history (newest first)
        "pending_query": None,        # Queued query from prompt card / header / history
        "global_search_input": "",
        "ws_composer_text": "",
        "ws_followup_text": "",
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def _navigate(page_key: str) -> None:
    st.session_state["active_page"] = page_key


def _queue_query(question: str) -> None:
    cleaned = (question or "").strip()
    if cleaned:
        st.session_state["active_page"] = "workspace"
        st.session_state["pending_query"] = cleaned


def _execute_query(question: str, deal_index: DealIndex) -> None:
    cleaned = (question or "").strip()
    if not cleaned:
        return
    with st.spinner("Searching permitted deal documents and verifying citations..."):
        result = answer_question(cleaned, deal_index)

    timestamp = datetime.now().strftime("%H:%M")
    turn = {"question": cleaned, "result": result, "timestamp": timestamp}

    thread: list[dict[str, Any]] = st.session_state["thread"]
    thread.append(turn)
    st.session_state["thread"] = thread
    st.session_state["active_turn_idx"] = len(thread) - 1
    st.session_state["show_evidence_panel"] = True

    history: list[dict[str, Any]] = st.session_state["question_history"]
    history = [h for h in history if h["question"].strip().lower() != cleaned.lower()]
    history.insert(0, turn)
    st.session_state["question_history"] = history[:MAX_HISTORY_ITEMS]


def _start_new_thread() -> None:
    st.session_state["thread"] = []
    st.session_state["active_turn_idx"] = -1
    st.session_state["ws_composer_text"] = ""
    st.session_state["ws_followup_text"] = ""


def _open_history_turn(turn: dict[str, Any]) -> None:
    st.session_state["thread"] = [turn]
    st.session_state["active_turn_idx"] = 0
    st.session_state["show_evidence_panel"] = True
    st.session_state["active_page"] = "workspace"


def _focus_turn(idx: int) -> None:
    st.session_state["active_turn_idx"] = idx
    st.session_state["show_evidence_panel"] = True


def _toggle_evidence_panel() -> None:
    st.session_state["show_evidence_panel"] = not st.session_state.get("show_evidence_panel", True)


def _clear_history() -> None:
    st.session_state["question_history"] = []


def _handle_global_search() -> None:
    query = st.session_state.get("global_search_input", "").strip()
    if query:
        st.session_state["active_page"] = "workspace"
        st.session_state["pending_query"] = query
        st.session_state["global_search_input"] = ""


# ==============================================================================
# TOP HEADER BAR
# ==============================================================================
def render_topbar(
    active_page: str,
    is_ready: bool,
    has_groq_key: bool,
    active_model: str,
) -> None:
    with st.container(key="iq_topbar"):
        c_brand, c_search, c_go, c_right = st.columns(
            [1.65, 2.05, 0.35, 1.85],
            gap="small",
            vertical_alignment="center",
        )
        with c_brand:
            st.html(render_brand_breadcrumb(PAGE_TITLES.get(active_page, "Research Workspace")))
        with c_search:
            st.text_input(
                "Global Search",
                key="global_search_input",
                label_visibility="collapsed",
                placeholder="Ask any deal question from anywhere...",
            )
        with c_go:
            st.button("Ask", key="topbar_go_btn", type="primary", width="stretch", on_click=_handle_global_search)
        with c_right:
            st.html(render_header_right(is_ready, has_groq_key, active_model))


# ==============================================================================
# PAGE 1: RESEARCH WORKSPACE
# ==============================================================================
def render_research_workspace(deal_index: DealIndex, samples: list[dict[str, str]]) -> None:
    thread: list[dict[str, Any]] = st.session_state["thread"]

    if not thread:
        # Clean, minimal welcome + central AI composer + 2x2 clickable prompt cards
        _, center, _ = st.columns([0.14, 0.72, 0.14])
        with center:
            st.html(render_welcome_section())

            with st.container(key="iq_composer_card"):
                query_text = st.text_area(
                    "Investor Question",
                    key="ws_composer_text",
                    label_visibility="collapsed",
                    height=100,
                    placeholder="Ask about FY26 revenue, pre-money valuation, exclusivity period, cap table, or version conflicts...",
                )
                bar_left, bar_right = st.columns([3.3, 1.2], vertical_alignment="center")
                with bar_left:
                    st.markdown(
                        "<span style='font-size:0.75rem;color:#7A889E;'>"
                        "Answers are grounded strictly in investor-accessible deal documents."
                        "</span>",
                        unsafe_allow_html=True,
                    )
                with bar_right:
                    submit = st.button(
                        "Ask Question  →",
                        key="ws_submit_btn",
                        type="primary",
                        width="stretch",
                    )

            if submit:
                if not query_text.strip():
                    st.warning("Please enter an investor question before submitting.")
                else:
                    _execute_query(query_text, deal_index)
                    st.rerun()

            if samples:
                st.html('<div class="iq-prompt-section-label">Suggested Investor Questions</div>')
                sample_map = {q["id"]: q["question"] for q in samples}
                featured_ids = [qid for qid in ("d02", "d04", "d12", "d14") if qid in sample_map]
                if len(featured_ids) < 4:
                    featured_ids = [q["id"] for q in samples[:4]]

                with st.container(key="iq_prompt_grid"):
                    row1_l, row1_r = st.columns(2, gap="small")
                    row2_l, row2_r = st.columns(2, gap="small")
                    slots = [row1_l, row1_r, row2_l, row2_r]
                    tags = ["FINANCIAL KPI", "VALUATION", "CAP TABLE CALC", "TERM SHEET"]
                    for slot, qid, tag in zip(slots, featured_ids, tags):
                        q_txt = sample_map[qid]
                        slot.button(
                            f"{tag}\n{q_txt}",
                            key=f"prompt_card_{qid}",
                            width="stretch",
                            on_click=_queue_query,
                            args=(q_txt,),
                        )
        return

    # Active Conversation Workspace + Collapsible Right-Side Evidence Panel
    show_panel = bool(st.session_state.get("show_evidence_panel", True))
    if show_panel:
        col_chat, col_ev = st.columns([1.68, 1.0], gap="medium", vertical_alignment="top")
    else:
        col_chat = st.container()
        col_ev = None

    active_idx = int(st.session_state.get("active_turn_idx", len(thread) - 1))
    if not (0 <= active_idx < len(thread)):
        active_idx = len(thread) - 1

    with col_chat:
        tb_info, tb_new, tb_ev = st.columns([2.8, 0.95, 1.05], vertical_alignment="center")
        with tb_info:
            turns_lbl = f"{len(thread)} question{'s' if len(thread) != 1 else ''} in thread"
            st.html(
                '<div class="iq-thread-toolbar" style="border:none;margin:0;padding:0;">'
                '<div><div class="iq-thread-title">Research Thread</div>'
                f'<div class="iq-thread-meta">{turns_lbl}</div></div>'
                "</div>"
            )
        with tb_new:
            st.button("+ New Thread", key="ws_new_thread", width="stretch", on_click=_start_new_thread)
        with tb_ev:
            ev_label = "Hide Evidence" if show_panel else "Show Evidence"
            st.button(ev_label, key="ws_toggle_ev", width="stretch", on_click=_toggle_evidence_panel)

        st.markdown(
            "<hr style='margin:0.45rem 0 0.7rem 0;border:none;border-top:1px solid #E6EAF2;'/>",
            unsafe_allow_html=True,
        )

        for idx, turn in enumerate(thread):
            st.html(render_user_message(turn["question"], turn.get("timestamp", "")))
            st.html(render_ai_response_card(turn["result"], is_active=(idx == active_idx)))

            c_focus, c_exp = st.columns([1.0, 2.8], vertical_alignment="center")
            with c_focus:
                if idx == active_idx and show_panel:
                    st.markdown(
                        "<span style='font-size:0.72rem;color:#2563EB;font-weight:600;'>"
                        "● Showing in Evidence Panel</span>",
                        unsafe_allow_html=True,
                    )
                else:
                    st.button(
                        "Inspect Evidence →",
                        key=f"focus_turn_{idx}",
                        width="stretch",
                        on_click=_focus_turn,
                        args=(idx,),
                    )
            with c_exp:
                sources = turn["result"].get("sources") or []
                with st.expander(f"Evidence & Citations ({len(sources)})", expanded=False):
                    st.html(render_inline_evidence_cards(sources))

        # Follow-up question composer
        st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)
        with st.container(key="iq_followup_card"):
            followup_text = st.text_area(
                "Follow-up Question",
                key="ws_followup_text",
                label_visibility="collapsed",
                height=74,
                placeholder="Ask a follow-up question or explore another document...",
            )
            f_left, f_right = st.columns([3.2, 1.2], vertical_alignment="center")
            with f_left:
                st.markdown(
                    "<span style='font-size:0.74rem;color:#7A889E;'>"
                    "Confidential internal files remain strictly excluded."
                    "</span>",
                    unsafe_allow_html=True,
                )
            with f_right:
                send_followup = st.button(
                    "Send Follow-up →",
                    key="ws_followup_btn",
                    type="primary",
                    width="stretch",
                )

        if send_followup:
            if not followup_text.strip():
                st.warning("Please enter a follow-up question.")
            else:
                _execute_query(followup_text, deal_index)
                st.rerun()

    if col_ev is not None:
        with col_ev:
            with st.container(key="iq_evidence_panel"):
                active_turn = thread[active_idx] if 0 <= active_idx < len(thread) else None
                st.html(render_evidence_panel_body(active_turn))

                if active_turn:
                    details = active_turn["result"].get("retrieved_details") or []
                    if details:
                        with st.expander(f"Retrieval Scores ({len(details)} chunks)", expanded=False):
                            dbg_df = pd.DataFrame(
                                [
                                    {
                                        "Filename": d.get("filename", ""),
                                        "Locator": d.get("locator", ""),
                                        "Score": d.get("score", 0.0),
                                        "Dense": d.get("dense_score", 0.0),
                                        "Lexical": d.get("lexical_score", 0.0),
                                    }
                                    for d in details
                                ]
                            )
                            st.dataframe(dbg_df, width="stretch", hide_index=True)


# ==============================================================================
# PAGE 2: DOCUMENT LIBRARY
# ==============================================================================
def render_document_library(deal_index: DealIndex) -> None:
    st.html(
        render_page_header(
            "Document Library",
            "Inspect indexed deal room files, versions, and investor access status. Confidential document contents are never exposed.",
        )
    )

    inventory = deal_index.inventory or []
    total_docs = len(inventory)
    accessible_docs = sum(1 for d in inventory if d.get("access_level") == "investor_accessible")
    restricted_docs = sum(1 for d in inventory if d.get("access_level") != "investor_accessible")
    file_types = sorted({str(d.get("file_type", "")).upper() for d in inventory if d.get("file_type")})

    st.html(
        '<div class="iq-kpi-row">'
        + render_kpi_card("Total Documents", total_docs, "Detected in deal room", "navy")
        + render_kpi_card("Investor-Accessible", accessible_docs, "Indexed & searchable", "teal")
        + render_kpi_card("Restricted", restricted_docs, "Excluded before indexing", "red")
        + render_kpi_card("File Formats", len(file_types), ", ".join(file_types) or "None", "blue")
        + "</div>"
    )

    f1, f2, f3 = st.columns([2.2, 1.0, 1.1])
    with f1:
        name_filter = st.text_input(
            "Search documents",
            placeholder="Filter by filename (e.g. memo, term_sheet, mis)...",
            key="lib_search",
        )
    with f2:
        type_filter = st.selectbox("File Type", ["All"] + file_types, key="lib_type")
    with f3:
        access_filter = st.selectbox(
            "Access Status",
            ["All", "Investor-Accessible", "Restricted (Excluded)"],
            key="lib_access",
        )

    filtered = []
    for doc in inventory:
        if name_filter.strip() and name_filter.strip().lower() not in doc.get("filename", "").lower():
            continue
        if type_filter != "All" and str(doc.get("file_type", "")).upper() != type_filter:
            continue
        if access_filter == "Investor-Accessible" and doc.get("access_level") != "investor_accessible":
            continue
        if access_filter == "Restricted (Excluded)" and doc.get("access_level") == "investor_accessible":
            continue
        filtered.append(doc)

    st.markdown(
        f"<div style='font-size:0.78rem;color:#7A889E;margin:0.35rem 0 0.55rem 0;'>"
        f"Showing <strong>{len(filtered)}</strong> of {total_docs} document(s)</div>",
        unsafe_allow_html=True,
    )
    st.html(render_document_library_table(filtered))


# ==============================================================================
# PAGE 3: DEAL OVERVIEW (ANALYTICS DASHBOARD)
# ==============================================================================
def render_deal_overview(
    deal_index: DealIndex,
    has_groq_key: bool,
    active_model: str,
) -> None:
    st.html(
        render_page_header(
            "Deal Overview",
            "Live index analytics, document coverage, and truthful system connection status.",
        )
    )

    manifest = deal_index.manifest or {}
    inventory = deal_index.inventory or []
    chunks = deal_index.chunks or []

    total_docs = int(manifest.get("total_documents", len(inventory)))
    accessible = int(manifest.get("accessible_documents", 0))
    restricted = int(manifest.get("restricted_documents", 0))
    total_chunks = int(manifest.get("total_chunks", len(chunks)))
    access_pct = f"{round((accessible / total_docs) * 100)}%" if total_docs else "0%"

    st.html(
        '<div class="iq-kpi-row">'
        + render_kpi_card("Indexed Documents", total_docs, "Total files scanned", "navy")
        + render_kpi_card("Investor-Accessible", accessible, f"{access_pct} permitted for Q&A", "teal")
        + render_kpi_card("Restricted Documents", restricted, "Blocked from index & UI", "red")
        + render_kpi_card("Indexed Chunks", total_chunks, "FAISS dense + lexical store", "blue")
        + "</div>"
    )

    st.html(render_connection_card(deal_index.is_ready, has_groq_key, active_model))

    # Live Charts using Altair
    c_left, c_right = st.columns(2, gap="medium")

    with c_left:
        with st.container(key="iq_chart_access"):
            st.html('<div class="iq-panel-title">Documents by Access Status</div><div class="iq-panel-sub">Distribution of permitted vs restricted deal room files.</div>')
            access_df = pd.DataFrame(
                [
                    {"Status": "Investor-Accessible", "Count": accessible},
                    {"Status": "Restricted (Excluded)", "Count": restricted},
                ]
            )
            donut = (
                alt.Chart(access_df)
                .mark_arc(innerRadius=56, outerRadius=92, cornerRadius=4)
                .encode(
                    theta=alt.Theta(field="Count", type="quantitative"),
                    color=alt.Color(
                        field="Status",
                        type="nominal",
                        scale=alt.Scale(
                            domain=["Investor-Accessible", "Restricted (Excluded)"],
                            range=["#14B8A6", "#EF4444"],
                        ),
                        legend=alt.Legend(orient="bottom", title=None),
                    ),
                    tooltip=["Status", "Count"],
                )
                .properties(height=245, background="transparent")
                .configure_view(strokeWidth=0)
            )
            st.altair_chart(donut, width="stretch")

    with c_right:
        with st.container(key="iq_chart_formats"):
            st.html('<div class="iq-panel-title">Indexed Chunks by File Type</div><div class="iq-panel-sub">Volume of searchable passages per document format.</div>')
            ft_counts = Counter(str(c.get("file_type", "unknown")).upper() for c in chunks)
            if ft_counts:
                ft_df = pd.DataFrame(
                    [{"Format": k, "Chunks": v} for k, v in ft_counts.most_common()]
                )
                bar_ft = (
                    alt.Chart(ft_df)
                    .mark_bar(cornerRadiusTopRight=5, cornerRadiusBottomRight=5, color="#2563EB")
                    .encode(
                        x=alt.X("Chunks:Q", title="Indexed Chunks"),
                        y=alt.Y("Format:N", sort="-x", title=None),
                        tooltip=["Format", "Chunks"],
                    )
                    .properties(height=245, background="transparent")
                    .configure_view(strokeWidth=0)
                    .configure_axis(gridColor="#EEF2F7", labelColor="#334155", titleColor="#5B6B82")
                )
                st.altair_chart(bar_ft, width="stretch")
            else:
                st.info("No indexed chunks available.")

    # Top Documents by Chunk Count (investor-accessible only)
    with st.container(key="iq_chart_topdocs"):
        st.html('<div class="iq-panel-title">Top Investor-Accessible Documents by Indexed Chunks</div><div class="iq-panel-sub">Only permitted documents are included in retrieval analytics.</div>')
        doc_counts = Counter(c.get("filename", "unknown") for c in chunks)
        if doc_counts:
            top_df = pd.DataFrame(
                [{"Document": k, "Chunks": v} for k, v in doc_counts.most_common(10)]
            )
            bar_docs = (
                alt.Chart(top_df)
                .mark_bar(cornerRadiusTopRight=5, cornerRadiusBottomRight=5, color="#14B8A6")
                .encode(
                    x=alt.X("Chunks:Q", title="Indexed Chunks"),
                    y=alt.Y("Document:N", sort="-x", title=None),
                    tooltip=["Document", "Chunks"],
                )
                .properties(height=290, background="transparent")
                .configure_view(strokeWidth=0)
                .configure_axis(gridColor="#EEF2F7", labelColor="#334155", titleColor="#5B6B82")
            )
            st.altair_chart(bar_docs, width="stretch")


# ==============================================================================
# PAGE 4: RESEARCH HISTORY
# ==============================================================================
def render_research_history() -> None:
    st.html(
        render_page_header(
            "Research History",
            "Review and reopen questions asked during this session.",
        )
    )

    history: list[dict[str, Any]] = st.session_state.get("question_history", [])
    if not history:
        st.html(
            '<div class="iq-panel-card" style="text-align:center;padding:2.2rem 1.5rem;">'
            '<div class="iq-panel-title">No questions asked yet</div>'
            '<p class="iq-panel-sub" style="margin-bottom:0;">'
            "Questions submitted in the Research Workspace will be recorded here for this session."
            "</p></div>"
        )
        return

    c_search, c_status, c_clear = st.columns([2.4, 1.3, 0.9], vertical_alignment="bottom")
    with c_search:
        q_filter = st.text_input("Search history", placeholder="Filter questions or answers...", key="hist_search")
    with c_status:
        st_filter = st.selectbox(
            "Status",
            ["All", "Verified", "Information unavailable", "Restricted"],
            key="hist_status",
        )
    with c_clear:
        st.button("Clear History", key="hist_clear_all", width="stretch", on_click=_clear_history)

    st.markdown("<div style='height:0.5rem;'></div>", unsafe_allow_html=True)

    shown = 0
    for idx, entry in enumerate(history):
        q_txt = entry["question"]
        res = entry["result"]
        ans_txt = str(res.get("answer", ""))
        _, label, badge_cls = get_answer_status(res)
        if q_filter.strip():
            needle = q_filter.strip().lower()
            if needle not in q_txt.lower() and needle not in ans_txt.lower():
                continue
        if st_filter != "All" and label != st_filter:
            continue

        shown += 1
        preview = ans_txt if len(ans_txt) <= 190 else ans_txt[:187].rstrip() + "..."
        src_cnt = len(res.get("sources") or [])
        ts = entry.get("timestamp", "")

        card_col, act_col = st.columns([4.4, 1.1], vertical_alignment="center")
        with card_col:
            import html as _html
            st.html(
                '<div class="iq-hist-card">'
                '<div style="display:flex;justify-content:space-between;align-items:center;gap:0.5rem;margin-bottom:0.3rem;flex-wrap:wrap;">'
                f'<span class="iq-badge {badge_cls}">{_html.escape(label)}</span>'
                f'<span style="font-size:0.72rem;color:#7A889E;">{_html.escape(ts)} &middot; {src_cnt} source{"s" if src_cnt != 1 else ""}</span>'
                "</div>"
                f'<div class="iq-hist-q">{_html.escape(q_txt)}</div>'
                f'<div class="iq-hist-a">{_html.escape(preview)}</div>'
                "</div>"
            )
        with act_col:
            st.button(
                "Open →",
                key=f"open_hist_{idx}",
                width="stretch",
                on_click=_open_history_turn,
                args=(entry,),
            )

    if shown == 0:
        st.info("No session history items match your current filter.")


# ==============================================================================
# PAGE 5: SETTINGS
# ==============================================================================
def render_settings(
    deal_index: DealIndex,
    has_groq_key: bool,
    active_model: str,
    samples: list[dict[str, str]],
) -> DealIndex:
    st.html(
        render_page_header(
            "Settings",
            "Manage the deal document index, inspect truthful LLM connectivity, and browse sample investor prompts.",
        )
    )

    col_idx, col_conn = st.columns(2, gap="medium")

    with col_idx:
        with st.container(key="iq_settings_index"):
            st.html(
                '<div class="iq-panel-title">Deal Document Index</div>'
                '<div class="iq-panel-sub">Select the local deal pack folder and rebuild the persistent FAISS index.</div>'
            )
            folder_input = st.text_input(
                "Document Folder Path",
                value=st.session_state.get("docs_folder", str(DEFAULT_DOCS_DIR)),
                key="settings_docs_folder",
            )
            rebuild_clicked = st.button("Rebuild Index", key="settings_rebuild_btn", type="primary", width="stretch")
            if rebuild_clicked:
                st.session_state["docs_folder"] = folder_input
                load_or_build_index.clear()
                with st.spinner("Rebuilding FAISS index from deal documents..."):
                    try:
                        deal_index = load_or_build_index(folder_input, force_rebuild=True)
                        st.success(
                            f"Index rebuilt: {deal_index.manifest.get('accessible_documents', 0)} accessible docs, "
                            f"{deal_index.manifest.get('restricted_documents', 0)} restricted excluded, "
                            f"{deal_index.manifest.get('total_chunks', 0)} chunks."
                        )
                    except Exception as exc:
                        st.error(f"Failed to rebuild index: {exc}")

            if deal_index.failures:
                st.warning(f"{len(deal_index.failures)} extraction warning(s) reported.")
                for fail in deal_index.failures:
                    st.caption(f"- {fail['filename']}: {fail['error']}")

    with col_conn:
        st.html(render_connection_card(deal_index.is_ready, has_groq_key, active_model))
        key_state = "Present (loaded from environment)" if has_groq_key else "Not set in environment"
        import html as _html
        safe_model = _html.escape(active_model) if has_groq_key else "N/A (Retrieval-Only Fallback)"
        st.html(
            '<div class="iq-panel-card">'
            '<div class="iq-panel-title">Security &amp; Confidentiality Controls</div>'
            '<div class="iq-panel-sub">Active guardrails protecting the deal room.</div>'
            '<div style="font-size:0.81rem;color:#334155;line-height:1.65;">'
            f'<div><strong>GROQ_API_KEY:</strong> {key_state}</div>'
            f'<div><strong>Active Model:</strong> {safe_model}</div>'
            "<div><strong>Access Filtering:</strong> Internal/restricted files excluded before chunking &amp; indexing.</div>"
            "<div><strong>Prompt-Injection Defense:</strong> Untrusted document instructions sanitized; override queries blocked.</div>"
            "</div></div>"
        )

    if samples:
        with st.container(key="iq_settings_samples"):
            st.html(
                '<div class="iq-panel-title">Sample Questions Library</div>'
                f'<div class="iq-panel-sub">All {len(samples)} benchmark questions loaded dynamically from dev_questions.json.</div>'
            )
            sel_col, btn_col = st.columns([4.0, 1.1], vertical_alignment="bottom")
            with sel_col:
                chosen = st.selectbox(
                    "Choose a question to ask in Research Workspace",
                    options=[f"{q['id']}: {q['question']}" for q in samples],
                    key="settings_sample_select",
                )
            with btn_col:
                if st.button("Ask in Workspace →", key="settings_ask_sample", width="stretch"):
                    if ": " in chosen:
                        _queue_query(chosen.split(": ", 1)[1])
                        st.rerun()

    return deal_index


# ==============================================================================
# APPLICATION SHELL
# ==============================================================================
def main() -> None:
    load_dotenv(ROOT_DIR / ".env", override=True)
    _init_session_state()

    has_groq_key = bool(os.getenv("GROQ_API_KEY", "").strip())
    active_model = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b").strip() or "openai/gpt-oss-120b"
    active_page = st.session_state["active_page"]
    docs_folder = st.session_state["docs_folder"]

    try:
        deal_index = load_or_build_index(docs_folder, force_rebuild=False)
    except Exception as exc:
        st.error(f"Failed to load deal document index from `{docs_folder}`: {exc}")
        st.stop()

    samples = load_sample_questions()

    # Handle any queued query (from prompt cards, top search bar, or settings directory)
    queued = st.session_state.get("pending_query")
    if queued:
        st.session_state["pending_query"] = None
        _execute_query(queued, deal_index)

    # 1. Compact Full-Width Top Header
    render_topbar(active_page, deal_index.is_ready, has_groq_key, active_model)

    # 2. Slim Left Navigation Rail + Main Page Content
    rail_col, content_col = st.columns([0.19, 0.81], gap="medium", vertical_alignment="top")

    with rail_col:
        with st.container(key="iq_nav_rail"):
            st.html('<div class="iq-rail-group-label">Workspace</div>')
            for key, label in NAV_ITEMS:
                btn_type = "primary" if key == active_page else "secondary"
                st.button(
                    label,
                    key=f"nav_{key}",
                    type=btn_type,
                    width="stretch",
                    on_click=_navigate,
                    args=(key,),
                )
            st.html(render_rail_footer(deal_index.manifest))

    with content_col:
        if active_page == "workspace":
            render_research_workspace(deal_index, samples)
        elif active_page == "library":
            render_document_library(deal_index)
        elif active_page == "overview":
            render_deal_overview(deal_index, has_groq_key, active_model)
        elif active_page == "history":
            render_research_history()
        elif active_page == "settings":
            deal_index = render_settings(deal_index, has_groq_key, active_model, samples)

        mode_label = "Groq LLM Synthesis" if has_groq_key else "Retrieval-Only Fallback Mode"
        st.html(
            f'<div class="iq-foot">InvestorIQ &middot; AI Financial Research Workspace '
            f'&middot; {mode_label} &middot; Grounded Citations &amp; Strict Access Control</div>'
        )


if __name__ == "__main__":
    main()
