"""CSS design system for the InvestorIQ AI Financial Research Workspace."""
from __future__ import annotations


def get_workspace_css() -> str:
    """Return CSS for the top-header + slim-rail + split-workspace SaaS layout."""
    return """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --iq-bg: #F7F8FC;
    --iq-surface: #FFFFFF;
    --iq-subtle-bg: #F1F4F9;
    --iq-primary: #172B4D;
    --iq-primary-soft: #334155;
    --iq-muted: #5B6B82;
    --iq-caption: #7A889E;
    --iq-accent: #2563EB;
    --iq-accent-hover: #1D4ED8;
    --iq-accent-soft: #EFF6FF;
    --iq-accent-border: #BFDBFE;
    --iq-teal: #14B8A6;
    --iq-teal-dark: #0F766E;
    --iq-teal-soft: #F0FDFA;
    --iq-teal-border: #99F6E4;
    --iq-amber: #D97706;
    --iq-amber-dark: #92400E;
    --iq-amber-soft: #FFFBEB;
    --iq-amber-border: #FDE68A;
    --iq-red: #DC2626;
    --iq-red-dark: #991B1B;
    --iq-red-soft: #FEF2F2;
    --iq-red-border: #FECACA;
    --iq-border: #E6EAF2;
    --iq-border-strong: #CBD5E1;
    --iq-shadow-xs: 0 1px 2px rgba(23, 43, 77, 0.04);
    --iq-shadow-sm: 0 1px 3px rgba(23, 43, 77, 0.05), 0 6px 18px rgba(23, 43, 77, 0.035);
    --iq-shadow-md: 0 4px 12px rgba(23, 43, 77, 0.06), 0 12px 28px rgba(23, 43, 77, 0.05);
}

/* Base typography & canvas */
html, body, .stApp, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif !important;
    color: var(--iq-primary);
}

.stApp {
    background-color: var(--iq-bg) !important;
}

/* Hide Streamlit default sidebar & chrome completely (replaced by top header + slim nav rail) */
section[data-testid="stSidebar"],
[data-testid="stSidebarCollapsedControl"],
[data-testid="collapsedControl"],
header[data-testid="stHeader"] {
    display: none !important;
}

.block-container {
    padding-top: 0.9rem !important;
    padding-bottom: 2.5rem !important;
    padding-left: 1.25rem !important;
    padding-right: 1.25rem !important;
    max-width: 1480px !important;
    margin: 0 auto !important;
}

/* =========================================================
   1. COMPACT TOP HEADER BAR
   ========================================================= */
.st-key-iq_topbar {
    background: var(--iq-surface);
    border: 1px solid var(--iq-border);
    border-radius: 14px;
    padding: 0.55rem 0.95rem;
    margin-bottom: 0.95rem;
    box-shadow: var(--iq-shadow-xs);
}

.st-key-iq_topbar [data-testid="stHorizontalBlock"] {
    align-items: center !important;
}

.st-key-iq_topbar [data-testid="stTextInput"] {
    margin-bottom: 0 !important;
}

.st-key-iq_topbar [data-testid="stTextInput"] input {
    background: var(--iq-bg) !important;
    border: 1px solid var(--iq-border) !important;
    border-radius: 10px !important;
    height: 36px !important;
    font-size: 0.84rem !important;
    color: var(--iq-primary) !important;
    padding: 0 0.85rem !important;
}

.st-key-iq_topbar [data-testid="stTextInput"] input:focus {
    background: var(--iq-surface) !important;
    border-color: var(--iq-accent) !important;
    box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.12) !important;
}

.st-key-iq_topbar button {
    height: 36px !important;
    min-height: 36px !important;
    border-radius: 9px !important;
    font-size: 0.8rem !important;
    font-weight: 600 !important;
    padding: 0 0.75rem !important;
}

.iq-brand-inline {
    display: flex;
    align-items: center;
    gap: 0.6rem;
    min-width: 0;
}

.iq-brand-name {
    font-size: 1.02rem;
    font-weight: 800;
    color: var(--iq-primary);
    letter-spacing: -0.025em;
    line-height: 1.1;
    white-space: nowrap;
}

.iq-brand-name span {
    color: var(--iq-accent);
}

.iq-brand-divider {
    width: 1px;
    height: 20px;
    background: var(--iq-border-strong);
    margin: 0 0.15rem;
    flex-shrink: 0;
}

.iq-page-crumb {
    font-size: 0.84rem;
    font-weight: 600;
    color: var(--iq-muted);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.iq-header-right {
    display: flex;
    align-items: center;
    justify-content: flex-end;
    gap: 0.55rem;
    flex-wrap: nowrap;
}

.iq-conn-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.36rem;
    padding: 0.28rem 0.65rem;
    border-radius: 999px;
    font-size: 0.72rem;
    font-weight: 600;
    white-space: nowrap;
}

.iq-conn-pill.ok {
    background: var(--iq-teal-soft);
    color: var(--iq-teal-dark);
    border: 1px solid var(--iq-teal-border);
}

.iq-conn-pill.warn {
    background: var(--iq-amber-soft);
    color: var(--iq-amber-dark);
    border: 1px solid var(--iq-amber-border);
}

.iq-conn-pill.err {
    background: var(--iq-red-soft);
    color: var(--iq-red-dark);
    border: 1px solid var(--iq-red-border);
}

.iq-conn-pill.info {
    background: var(--iq-accent-soft);
    color: var(--iq-accent-hover);
    border: 1px solid var(--iq-accent-border);
}

.iq-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    display: inline-block;
    flex-shrink: 0;
}

.iq-dot.teal { background: var(--iq-teal); }
.iq-dot.amber { background: var(--iq-amber); }
.iq-dot.blue { background: var(--iq-accent); }
.iq-dot.red { background: var(--iq-red); }

.iq-avatar {
    display: inline-flex;
    align-items: center;
    gap: 0.42rem;
    padding: 0.2rem 0.55rem 0.2rem 0.22rem;
    border: 1px solid var(--iq-border);
    border-radius: 999px;
    background: var(--iq-bg);
    white-space: nowrap;
}

.iq-avatar-circle {
    width: 26px;
    height: 26px;
    border-radius: 50%;
    background: linear-gradient(135deg, #172B4D 0%, #2563EB 100%);
    color: #FFFFFF;
    font-size: 0.68rem;
    font-weight: 700;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    letter-spacing: 0.02em;
}

.iq-avatar-label {
    font-size: 0.74rem;
    font-weight: 600;
    color: var(--iq-primary);
}

/* =========================================================
   2. SLIM LEFT NAVIGATION RAIL
   ========================================================= */
.st-key-iq_nav_rail {
    background: var(--iq-surface);
    border: 1px solid var(--iq-border);
    border-radius: 14px;
    padding: 0.75rem 0.55rem;
    box-shadow: var(--iq-shadow-xs);
    position: sticky;
    top: 0.9rem;
}

.iq-rail-group-label {
    font-size: 0.65rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--iq-caption);
    padding: 0.2rem 0.55rem 0.42rem 0.55rem;
}

.st-key-iq_nav_rail button {
    justify-content: flex-start !important;
    text-align: left !important;
    border-radius: 9px !important;
    font-size: 0.82rem !important;
    font-weight: 500 !important;
    padding: 0.52rem 0.68rem !important;
    margin-bottom: 0.12rem !important;
    transition: all 0.14s ease !important;
    min-height: 38px !important;
    box-shadow: none !important;
}

.st-key-iq_nav_rail button[kind="secondary"] {
    background: transparent !important;
    border: 1px solid transparent !important;
    color: var(--iq-primary-soft) !important;
}

.st-key-iq_nav_rail button[kind="secondary"]:hover {
    background: var(--iq-bg) !important;
    color: var(--iq-primary) !important;
    border-color: var(--iq-border) !important;
}

.st-key-iq_nav_rail button[kind="primary"] {
    background: var(--iq-accent-soft) !important;
    color: var(--iq-accent-hover) !important;
    border: 1px solid var(--iq-accent-border) !important;
    border-left: 3px solid var(--iq-accent) !important;
    font-weight: 650 !important;
}

.st-key-iq_nav_rail button p {
    font-size: 0.81rem !important;
    white-space: nowrap !important;
    overflow: hidden !important;
    text-overflow: ellipsis !important;
}

.iq-rail-divider {
    height: 1px;
    background: var(--iq-border);
    margin: 0.65rem 0.35rem;
}

.iq-rail-foot {
    padding: 0.55rem 0.55rem 0.15rem 0.55rem;
}

.iq-rail-stat-row {
    display: flex;
    justify-content: space-between;
    font-size: 0.72rem;
    color: var(--iq-muted);
    margin-bottom: 0.28rem;
}

.iq-rail-stat-row strong {
    color: var(--iq-primary);
    font-variant-numeric: tabular-nums;
}

.iq-rail-shield {
    margin-top: 0.5rem;
    padding: 0.42rem 0.52rem;
    border-radius: 8px;
    background: var(--iq-teal-soft);
    border: 1px solid var(--iq-teal-border);
    color: var(--iq-teal-dark);
    font-size: 0.68rem;
    font-weight: 600;
    line-height: 1.3;
    text-align: center;
}

/* =========================================================
   3. RESEARCH WORKSPACE — WELCOME & COMPOSER
   ========================================================= */
.iq-ws-welcome {
    text-align: center;
    padding: 1.8rem 1rem 1.25rem 1rem;
    max-width: 720px;
    margin: 0 auto;
}

.iq-ws-eyebrow {
    display: inline-flex;
    align-items: center;
    gap: 0.38rem;
    background: var(--iq-surface);
    border: 1px solid var(--iq-border);
    color: var(--iq-accent);
    font-size: 0.72rem;
    font-weight: 650;
    letter-spacing: 0.03em;
    padding: 0.24rem 0.72rem;
    border-radius: 999px;
    margin-bottom: 0.75rem;
    box-shadow: var(--iq-shadow-xs);
}

.iq-ws-heading {
    font-size: 2rem;
    font-weight: 800;
    color: var(--iq-primary);
    letter-spacing: -0.03em;
    line-height: 1.15;
    margin: 0 0 0.5rem 0;
}

.iq-ws-sub {
    font-size: 0.94rem;
    color: var(--iq-muted);
    line-height: 1.55;
    margin: 0;
}

/* Central AI Composer Card */
.st-key-iq_composer_card,
.st-key-iq_followup_card {
    background: var(--iq-surface);
    border: 1.5px solid var(--iq-border);
    border-radius: 16px;
    padding: 0.95rem 1.1rem 0.85rem 1.1rem;
    box-shadow: var(--iq-shadow-md);
    transition: border-color 0.16s ease, box-shadow 0.16s ease;
}

.st-key-iq_composer_card:focus-within,
.st-key-iq_followup_card:focus-within {
    border-color: var(--iq-accent);
    box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.10), var(--iq-shadow-md);
}

.st-key-iq_composer_card textarea,
.st-key-iq_followup_card textarea {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0.25rem 0.2rem !important;
    font-size: 0.96rem !important;
    line-height: 1.55 !important;
    color: var(--iq-primary) !important;
    resize: none !important;
}

.st-key-iq_composer_card textarea:focus,
.st-key-iq_followup_card textarea:focus {
    outline: none !important;
    box-shadow: none !important;
}

/* Prompt cards grid */
.iq-prompt-section-label {
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.07em;
    text-transform: uppercase;
    color: var(--iq-caption);
    margin: 1.4rem 0 0.55rem 0;
}

.st-key-iq_prompt_grid button {
    background: var(--iq-surface) !important;
    border: 1px solid var(--iq-border) !important;
    border-radius: 12px !important;
    color: var(--iq-primary) !important;
    text-align: left !important;
    justify-content: flex-start !important;
    align-items: flex-start !important;
    padding: 0.85rem 1rem !important;
    min-height: 82px !important;
    box-shadow: var(--iq-shadow-xs) !important;
    transition: all 0.16s ease !important;
    white-space: normal !important;
}

.st-key-iq_prompt_grid button:hover {
    border-color: var(--iq-accent) !important;
    background: var(--iq-accent-soft) !important;
    transform: translateY(-2px);
    box-shadow: var(--iq-shadow-sm) !important;
}

.st-key-iq_prompt_grid button p {
    font-size: 0.84rem !important;
    font-weight: 500 !important;
    line-height: 1.42 !important;
    color: var(--iq-primary) !important;
    white-space: normal !important;
    text-align: left !important;
}

/* Primary action buttons in content area */
button[kind="primary"] {
    background: var(--iq-accent) !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-size: 0.86rem !important;
    box-shadow: 0 2px 8px rgba(37, 99, 235, 0.22) !important;
    transition: all 0.14s ease !important;
}

button[kind="primary"]:hover {
    background: var(--iq-accent-hover) !important;
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(37, 99, 235, 0.28) !important;
}

button[kind="secondary"] {
    background: var(--iq-surface) !important;
    color: var(--iq-primary) !important;
    border: 1px solid var(--iq-border-strong) !important;
    border-radius: 9px !important;
    font-weight: 500 !important;
    font-size: 0.82rem !important;
    transition: all 0.14s ease !important;
}

button[kind="secondary"]:hover {
    border-color: var(--iq-accent) !important;
    color: var(--iq-accent) !important;
    background: var(--iq-accent-soft) !important;
}

/* =========================================================
   4. CONVERSATION THREAD & AI RESPONSE CARDS
   ========================================================= */
.iq-thread-toolbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.5rem;
    padding-bottom: 0.55rem;
    border-bottom: 1px solid var(--iq-border);
    margin-bottom: 0.75rem;
}

.iq-thread-title {
    font-size: 0.88rem;
    font-weight: 700;
    color: var(--iq-primary);
}

.iq-thread-meta {
    font-size: 0.74rem;
    color: var(--iq-caption);
}

.iq-msg-user-wrap {
    display: flex;
    justify-content: flex-end;
    margin: 0.65rem 0 0.5rem 0;
}

.iq-msg-user {
    background: var(--iq-primary);
    color: #FFFFFF;
    border-radius: 14px 14px 3px 14px;
    padding: 0.72rem 1rem;
    max-width: 84%;
    font-size: 0.91rem;
    line-height: 1.48;
    font-weight: 500;
    box-shadow: var(--iq-shadow-xs);
}

.iq-msg-user-meta {
    font-size: 0.67rem;
    color: #CBD5E1;
    margin-top: 0.25rem;
    text-align: right;
}

.iq-ai-card {
    background: var(--iq-surface);
    border: 1px solid var(--iq-border);
    border-radius: 14px;
    padding: 1.05rem 1.25rem;
    margin-bottom: 0.45rem;
    box-shadow: var(--iq-shadow-sm);
    border-top: 3px solid var(--iq-teal);
}

.iq-ai-card.status-unavailable {
    border-top-color: var(--iq-amber);
}

.iq-ai-card.status-restricted {
    border-top-color: var(--iq-red);
}

.iq-ai-card.is-active {
    border-color: var(--iq-accent-border);
    box-shadow: 0 0 0 2px rgba(37, 99, 235, 0.08), var(--iq-shadow-sm);
}

.iq-ai-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.5rem;
    flex-wrap: wrap;
    margin-bottom: 0.65rem;
    padding-bottom: 0.55rem;
    border-bottom: 1px solid #F1F4F9;
}

.iq-ai-sender {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    font-size: 0.79rem;
    font-weight: 700;
    color: var(--iq-primary);
}

.iq-badges {
    display: flex;
    align-items: center;
    gap: 0.35rem;
    flex-wrap: wrap;
}

.iq-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.3rem;
    font-size: 0.69rem;
    font-weight: 650;
    padding: 0.16rem 0.52rem;
    border-radius: 999px;
    white-space: nowrap;
}

.iq-badge.verified   { background: var(--iq-teal-soft); color: var(--iq-teal-dark); border: 1px solid var(--iq-teal-border); }
.iq-badge.unavailable{ background: var(--iq-amber-soft); color: var(--iq-amber-dark); border: 1px solid var(--iq-amber-border); }
.iq-badge.restricted { background: var(--iq-red-soft); color: var(--iq-red-dark); border: 1px solid var(--iq-red-border); }
.iq-badge.blue       { background: var(--iq-accent-soft); color: var(--iq-accent-hover); border: 1px solid var(--iq-accent-border); }
.iq-badge.slate      { background: var(--iq-subtle-bg); color: var(--iq-primary-soft); border: 1px solid var(--iq-border); }

.iq-ai-body {
    font-size: 0.94rem;
    line-height: 1.68;
    color: var(--iq-primary);
}

.iq-val {
    display: inline-block;
    background: var(--iq-accent-soft);
    color: #1E3A8A;
    border: 1px solid var(--iq-accent-border);
    border-radius: 5px;
    padding: 0.01rem 0.36rem;
    font-weight: 700;
    font-variant-numeric: tabular-nums;
    font-size: 0.94em;
    margin: 0 0.03rem;
}

.iq-conflict-banner {
    margin-top: 0.8rem;
    background: var(--iq-amber-soft);
    border: 1px solid var(--iq-amber-border);
    border-left: 3px solid var(--iq-amber);
    border-radius: 9px;
    padding: 0.65rem 0.85rem;
}

.iq-conflict-label {
    font-size: 0.69rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--iq-amber-dark);
    margin-bottom: 0.22rem;
}

.iq-conflict-text {
    font-size: 0.81rem;
    color: #78350F;
    line-height: 1.5;
}

.iq-note-strip {
    margin-top: 0.65rem;
    background: var(--iq-bg);
    border: 1px solid var(--iq-border);
    border-radius: 8px;
    padding: 0.48rem 0.72rem;
    font-size: 0.76rem;
    color: var(--iq-muted);
    line-height: 1.45;
}

.iq-err-strip {
    margin-bottom: 0.6rem;
    background: var(--iq-red-soft);
    border: 1px solid var(--iq-red-border);
    border-left: 3px solid var(--iq-red);
    border-radius: 9px;
    padding: 0.55rem 0.8rem;
    font-size: 0.79rem;
    color: var(--iq-red-dark);
}

/* Loading pulse card */
@keyframes iqPulse {
    0%, 100% { opacity: 0.45; }
    50% { opacity: 1; }
}

.iq-loading-dot {
    display: inline-block;
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: var(--iq-accent);
    margin-right: 4px;
    animation: iqPulse 1.2s ease-in-out infinite;
}

/* =========================================================
   5. RIGHT-SIDE CONTEXTUAL EVIDENCE PANEL
   ========================================================= */
.st-key-iq_evidence_panel {
    background: var(--iq-surface);
    border: 1px solid var(--iq-border);
    border-radius: 14px;
    padding: 0.9rem 0.95rem;
    box-shadow: var(--iq-shadow-xs);
    position: sticky;
    top: 0.9rem;
}

.iq-ev-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-bottom: 0.6rem;
    margin-bottom: 0.7rem;
    border-bottom: 1px solid var(--iq-border);
}

.iq-ev-title {
    font-size: 0.82rem;
    font-weight: 700;
    color: var(--iq-primary);
    letter-spacing: -0.01em;
}

.iq-ev-sub {
    font-size: 0.72rem;
    color: var(--iq-caption);
    margin-bottom: 0.65rem;
    line-height: 1.4;
}

.iq-ev-card {
    background: var(--iq-bg);
    border: 1px solid var(--iq-border);
    border-radius: 11px;
    padding: 0.75rem 0.82rem;
    margin-bottom: 0.65rem;
}

.iq-ev-card.ver-latest { border-left: 3px solid var(--iq-teal); }
.iq-ev-card.ver-superseded { border-left: 3px solid var(--iq-amber); }

.iq-ev-file-row {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 0.4rem;
    margin-bottom: 0.4rem;
}

.iq-ev-filename {
    font-size: 0.79rem;
    font-weight: 700;
    color: var(--iq-primary);
    word-break: break-word;
    line-height: 1.3;
}

.iq-ft {
    display: inline-block;
    font-size: 0.62rem;
    font-weight: 700;
    padding: 0.12rem 0.38rem;
    border-radius: 4px;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    flex-shrink: 0;
}

.iq-ft.pdf  { background: #FEE2E2; color: #B91C1C; }
.iq-ft.docx { background: #DBEAFE; color: #1D4ED8; }
.iq-ft.xlsx { background: #DCFCE7; color: #15803D; }
.iq-ft.csv  { background: #CCFBF1; color: #0F766E; }
.iq-ft.md   { background: #E2E8F0; color: #334155; }
.iq-ft.txt  { background: #F3E8FF; color: #7E22CE; }

.iq-ev-ref-chips {
    display: flex;
    flex-wrap: wrap;
    gap: 0.3rem;
    margin-bottom: 0.45rem;
}

.iq-chip {
    font-size: 0.67rem;
    font-weight: 550;
    color: var(--iq-primary-soft);
    background: var(--iq-surface);
    border: 1px solid var(--iq-border);
    border-radius: 6px;
    padding: 0.13rem 0.42rem;
}

.iq-ev-quote {
    background: var(--iq-surface);
    border: 1px solid var(--iq-border);
    border-left: 2.5px solid var(--iq-accent);
    border-radius: 7px;
    padding: 0.5rem 0.65rem;
    font-size: 0.76rem;
    line-height: 1.48;
    color: #334155;
}

.iq-ev-empty {
    background: var(--iq-bg);
    border: 1px dashed var(--iq-border-strong);
    border-radius: 10px;
    padding: 1.15rem 0.85rem;
    text-align: center;
    font-size: 0.78rem;
    color: var(--iq-caption);
    line-height: 1.45;
}

/* Inline evidence cards inside expander */
.iq-inline-ev-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
    gap: 0.65rem;
}

/* =========================================================
   6. DOCUMENT LIBRARY, DEAL OVERVIEW, HISTORY & SETTINGS
   ========================================================= */
.iq-page-header {
    margin-bottom: 1rem;
}

.iq-page-h1 {
    font-size: 1.42rem;
    font-weight: 800;
    color: var(--iq-primary);
    letter-spacing: -0.025em;
    margin: 0 0 0.2rem 0;
}

.iq-page-desc {
    font-size: 0.86rem;
    color: var(--iq-muted);
    margin: 0;
}

.iq-kpi-row {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 0.8rem;
    margin-bottom: 1rem;
}

.iq-kpi-card {
    background: var(--iq-surface);
    border: 1px solid var(--iq-border);
    border-radius: 14px;
    padding: 1rem 1.15rem;
    box-shadow: var(--iq-shadow-xs);
    position: relative;
    overflow: hidden;
}

.iq-kpi-card::before {
    content: "";
    position: absolute;
    left: 0;
    top: 0;
    bottom: 0;
    width: 3.5px;
    background: var(--iq-accent);
}

.iq-kpi-card.teal::before { background: var(--iq-teal); }
.iq-kpi-card.red::before { background: var(--iq-red); }
.iq-kpi-card.navy::before { background: var(--iq-primary); }

.iq-kpi-label {
    font-size: 0.72rem;
    font-weight: 650;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--iq-caption);
    margin-bottom: 0.35rem;
}

.iq-kpi-value {
    font-size: 1.85rem;
    font-weight: 800;
    color: var(--iq-primary);
    line-height: 1.1;
    font-variant-numeric: tabular-nums;
}

.iq-kpi-sub {
    font-size: 0.74rem;
    color: var(--iq-muted);
    margin-top: 0.32rem;
}

.iq-panel-card {
    background: var(--iq-surface);
    border: 1px solid var(--iq-border);
    border-radius: 14px;
    padding: 1.1rem 1.25rem;
    box-shadow: var(--iq-shadow-xs);
    margin-bottom: 0.9rem;
}

.st-key-iq_chart_access,
.st-key-iq_chart_formats,
.st-key-iq_chart_topdocs,
.st-key-iq_settings_index,
.st-key-iq_settings_samples {
    background: var(--iq-surface);
    border: 1px solid var(--iq-border);
    border-radius: 14px;
    padding: 1.05rem 1.2rem 0.95rem 1.2rem;
    box-shadow: var(--iq-shadow-xs);
    margin-bottom: 0.9rem;
}

.iq-panel-title {
    font-size: 0.92rem;
    font-weight: 700;
    color: var(--iq-primary);
    margin: 0 0 0.25rem 0;
}

.iq-panel-sub {
    font-size: 0.78rem;
    color: var(--iq-caption);
    margin: 0 0 0.75rem 0;
}

/* Document Library Table */
.iq-doc-table-wrap {
    background: var(--iq-surface);
    border: 1px solid var(--iq-border);
    border-radius: 14px;
    overflow-x: auto;
    box-shadow: var(--iq-shadow-xs);
}

.iq-doc-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.82rem;
}

.iq-doc-table th {
    background: var(--iq-bg);
    color: var(--iq-caption);
    font-size: 0.69rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    text-align: left;
    padding: 0.7rem 0.95rem;
    border-bottom: 1px solid var(--iq-border);
}

.iq-doc-table td {
    padding: 0.72rem 0.95rem;
    border-bottom: 1px solid #F1F4F9;
    color: var(--iq-primary);
    vertical-align: middle;
}

.iq-doc-table tr:last-child td {
    border-bottom: none;
}

.iq-doc-table tr:hover td {
    background: #FAFBFD;
}

/* History Card */
.iq-hist-card {
    background: var(--iq-surface);
    border: 1px solid var(--iq-border);
    border-radius: 12px;
    padding: 0.9rem 1.05rem;
    box-shadow: var(--iq-shadow-xs);
    margin-bottom: 0.25rem;
}

.iq-hist-q {
    font-size: 0.9rem;
    font-weight: 700;
    color: var(--iq-primary);
    margin-bottom: 0.25rem;
}

.iq-hist-a {
    font-size: 0.81rem;
    color: var(--iq-muted);
    line-height: 1.45;
}

/* Expanders */
[data-testid="stExpander"] {
    background: var(--iq-surface) !important;
    border: 1px solid var(--iq-border) !important;
    border-radius: 11px !important;
    overflow: hidden;
    box-shadow: none !important;
}

[data-testid="stExpander"] summary {
    font-size: 0.82rem !important;
    font-weight: 600 !important;
    color: var(--iq-primary) !important;
}

/* Inputs & Selectboxes */
.stTextInput input, .stSelectbox div[data-baseweb="select"] > div {
    background: var(--iq-surface) !important;
    border-color: var(--iq-border-strong) !important;
    border-radius: 9px !important;
    color: var(--iq-primary) !important;
}

/* Responsive breakpoints */
@media (max-width: 1080px) {
    .iq-kpi-row {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }
    .iq-ws-heading {
        font-size: 1.65rem;
    }
}

@media (max-width: 680px) {
    .iq-kpi-row {
        grid-template-columns: 1fr;
    }
    .iq-avatar-label,
    .iq-brand-divider,
    .iq-page-crumb {
        display: none;
    }
    .st-key-iq_nav_rail,
    .st-key-iq_evidence_panel {
        position: static;
    }
}

.iq-foot {
    text-align: center;
    font-size: 0.72rem;
    color: var(--iq-caption);
    margin-top: 1.6rem;
    padding-top: 0.85rem;
    border-top: 1px solid var(--iq-border);
}
</style>
""".strip()
