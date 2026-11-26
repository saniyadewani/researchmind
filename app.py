import re

import streamlit as st
import os

# Load API keys from Streamlit Cloud secrets
for key in ["GROQ_API_KEY", "TAVILY_API_KEY"]:
    if key in st.secrets:
        os.environ[key] = st.secrets[key]

from agents import build_search_agent, build_reader_agent, writer_chain, critic_chain

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="ResearchMind · AI Research Agent",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
# Strategy: force ONE light text color on everything (".stApp *"), then re-colour
# the accent elements with a more specific selector (".stApp .class"). Both use
# !important, and the more specific selector wins, so text is always visible.
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Mono:wght@300;400;500&family=DM+Sans:ital,wght@0,300;0,400;0,500;1,300&display=swap');

/* ── Base: dark background + light text everywhere ── */
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp {
    color-scheme: dark;
    background: #0a0a0f;
    background-image:
        radial-gradient(ellipse 80% 50% at 20% -10%, rgba(255,140,50,0.12) 0%, transparent 60%),
        radial-gradient(ellipse 60% 40% at 80% 110%, rgba(255,80,30,0.08) 0%, transparent 55%);
}
.stApp, .stApp * { color: #e8e4dc !important; }

#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 2rem 3rem 4rem; max-width: 1200px; }

/* ── Hero ── */
.hero { text-align: center; padding: 3rem 0 2rem; }
.stApp .hero-eyebrow {
    font-family: 'DM Mono', monospace; font-size: 0.7rem; font-weight: 500;
    letter-spacing: 0.25em; text-transform: uppercase;
    color: #ff8c32 !important; margin-bottom: 1rem;
}
.stApp .hero h1 {
    font-family: 'Syne', sans-serif; font-size: clamp(2.8rem, 6vw, 5rem);
    font-weight: 800; line-height: 1.0; letter-spacing: -0.03em;
    color: #f5f0e6 !important; margin: 0 0 1rem; padding: 0;
}
.stApp .hero h1 span { color: #ff8c32 !important; }
.stApp .hero-sub {
    font-size: 1.05rem; font-weight: 300; max-width: 520px;
    margin: 0 auto; line-height: 1.65; color: #b5aea4 !important;
}
.divider {
    height: 1px; margin: 2rem 0;
    background: linear-gradient(90deg, transparent, rgba(255,140,50,0.3), transparent);
}

/* ── Cards (keyed containers) ── */
.st-key-input_card {
    background: rgba(255,255,255,0.04); border: 1px solid rgba(255,140,50,0.2);
    border-radius: 16px; padding: 1.8rem 2.2rem; margin-bottom: 1rem;
}
.st-key-report_panel {
    background: rgba(255,255,255,0.04); border: 1px solid rgba(255,140,50,0.25);
    border-radius: 16px; padding: 2rem 2.5rem; margin: 1rem 0;
}
.st-key-feedback_panel {
    background: rgba(255,255,255,0.04); border: 1px solid rgba(80,200,120,0.25);
    border-radius: 16px; padding: 2rem 2.5rem; margin: 1rem 0;
}
.stApp .panel-label {
    font-family: 'DM Mono', monospace; font-size: 0.72rem; letter-spacing: 0.2em;
    text-transform: uppercase; margin-bottom: 1.2rem; padding-bottom: 0.7rem;
}
.stApp .panel-label.orange { color: #ff8c32 !important; border-bottom: 1px solid rgba(255,140,50,0.2); }
.stApp .panel-label.green  { color: #50c878 !important; border-bottom: 1px solid rgba(80,200,120,0.2); }
.stApp .try-label {
    font-family: 'DM Mono', monospace; font-size: 0.68rem; letter-spacing: 0.1em;
    color: #9a9288 !important; margin-bottom: 0.4rem;
}

/* ── Text input ── */
.stApp input, .stApp textarea {
    color: #f5f0e6 !important;
    -webkit-text-fill-color: #f5f0e6 !important;
    caret-color: #ff8c32 !important;
}
.stApp input::placeholder, .stApp textarea::placeholder {
    color: #8a8279 !important; -webkit-text-fill-color: #8a8279 !important; opacity: 1 !important;
}
[data-baseweb="input"], [data-baseweb="base-input"] {
    background: rgba(255,255,255,0.06) !important; border-radius: 10px !important;
}
[data-baseweb="input"] { border: 1px solid rgba(255,140,50,0.3) !important; }
[data-baseweb="input"]:focus-within {
    border-color: #ff8c32 !important; box-shadow: 0 0 0 3px rgba(255,140,50,0.15) !important;
}
.stApp .stTextInput label, .stApp .stTextInput label * {
    font-family: 'DM Mono', monospace; font-size: 0.72rem; letter-spacing: 0.15em;
    text-transform: uppercase; color: #ff8c32 !important;
}

/* ── Buttons ── */
.stButton > button, .stDownloadButton > button { width: 100%; border-radius: 10px !important; }
.stApp [data-testid="stBaseButton-primary"] {
    background: linear-gradient(135deg, #ff8c32 0%, #ff5a1a 100%) !important;
    border: none !important; padding: 0.7rem 2rem !important;
    box-shadow: 0 4px 20px rgba(255,140,50,0.3) !important;
}
.stApp [data-testid="stBaseButton-primary"],
.stApp [data-testid="stBaseButton-primary"] * {
    color: #0a0a0f !important; font-family: 'Syne', sans-serif; font-weight: 700;
}
.stApp [data-testid="stBaseButton-secondary"] {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(255,255,255,0.12) !important;
}
.stApp [data-testid="stBaseButton-secondary"]:hover { border-color: #ff8c32 !important; }
.stApp [data-testid="stBaseButton-secondary"]:hover * { color: #ff8c32 !important; }

/* ── Pipeline step cards ── */
.step-card {
    background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.1);
    border-radius: 14px; padding: 1.2rem 1.6rem; margin-bottom: 1rem;
    position: relative; overflow: hidden;
}
.step-card.active { border-color: rgba(255,140,50,0.5); background: rgba(255,140,50,0.06); }
.step-card.done   { border-color: rgba(80,200,120,0.4); background: rgba(80,200,120,0.05); }
.step-card::before {
    content: ''; position: absolute; left: 0; top: 0; bottom: 0; width: 3px;
    background: rgba(255,255,255,0.08);
}
.step-card.active::before { background: #ff8c32; }
.step-card.done::before   { background: #50c878; }
.step-header { display: flex; align-items: center; gap: 0.8rem; }
.stApp .step-num   { font-family: 'DM Mono', monospace; font-size: 0.68rem; letter-spacing: 0.15em; color: #ff8c32 !important; }
.stApp .step-title { font-family: 'Syne', sans-serif; font-size: 0.95rem; font-weight: 700; color: #f5f0e6 !important; }
.stApp .step-status { margin-left: auto; font-family: 'DM Mono', monospace; font-size: 0.68rem; letter-spacing: 0.1em; }
.stApp .step-desc  { font-size: 0.82rem; margin-top: 0.3rem; color: #9a9288 !important; }
.stApp .status-waiting { color: #8a8279 !important; }
.stApp .status-running { color: #ff8c32 !important; animation: pulse 1.2s ease-in-out infinite; }
.stApp .status-done    { color: #50c878 !important; }
@keyframes pulse { 0%,100% { opacity: 1; } 50% { opacity: 0.35; } }

.stApp .section-heading {
    font-family: 'Syne', sans-serif; font-size: 1.3rem; font-weight: 700;
    color: #f5f0e6 !important; margin: 0 0 1rem;
}
.stApp .notice {
    font-family: 'DM Mono', monospace; font-size: 0.72rem; text-align: center;
    margin-top: 3rem; letter-spacing: 0.08em; color: #8a8279 !important;
}

/* ── Markdown content (report, feedback, raw outputs) ── */
.stApp [data-testid="stMarkdownContainer"] h1,
.stApp [data-testid="stMarkdownContainer"] h2,
.stApp [data-testid="stMarkdownContainer"] h3,
.stApp [data-testid="stMarkdownContainer"] h4 {
    font-family: 'Syne', sans-serif; color: #f5f0e6 !important;
}
.stApp [data-testid="stMarkdownContainer"] strong { color: #ffffff !important; }
.stApp [data-testid="stMarkdownContainer"] a { color: #ff8c32 !important; }
.stApp [data-testid="stMarkdownContainer"] code {
    color: #ffb27a !important; background: rgba(255,255,255,0.08) !important;
}
.stApp [data-testid="stMarkdownContainer"] pre { background: rgba(255,255,255,0.06) !important; }
.stApp [data-testid="stMarkdownContainer"] blockquote { border-left: 3px solid #ff8c32 !important; }
.stApp [data-testid="stMarkdownContainer"] hr { border-color: rgba(255,255,255,0.15) !important; }
.stApp [data-testid="stMarkdownContainer"] table,
.stApp [data-testid="stMarkdownContainer"] th,
.stApp [data-testid="stMarkdownContainer"] td {
    border-color: rgba(255,255,255,0.15) !important; background: transparent !important;
}
.stApp [data-testid="stMarkdownContainer"] th { background: rgba(255,255,255,0.07) !important; }

/* ── Expanders & alerts ── */
[data-testid="stExpander"] {
    background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 12px;
}
[data-testid="stAlert"] {
    background: rgba(255,140,50,0.12) !important; border: 1px solid rgba(255,140,50,0.3) !important;
    border-radius: 10px;
}
            
/* Fix research topic input visibility */
.stTextInput input {
    background-color: #ffffff !important;
    color: #222222 !important;
    -webkit-text-fill-color: #222222 !important;
    border: 1px solid #ff8c32 !important;
}

/* Placeholder text */
.stTextInput input::placeholder {
    color: #777777 !important;
    opacity: 1 !important;
}
</style>
""", unsafe_allow_html=True)


# ── Constants & helpers ───────────────────────────────────────────────────────
STEPS = [
    ("search", "01", "Search Agent", "Gathers recent web information"),
    ("reader", "02", "Reader Agent", "Scrapes & extracts deep content"),
    ("writer", "03", "Writer Chain", "Drafts the full research report"),
    ("critic", "04", "Critic Chain", "Reviews & scores the report"),
]
STATUS = {
    "waiting": ("WAITING", "status-waiting", ""),
    "running": ("● RUNNING", "status-running", "active"),
    "done":    ("✓ DONE", "status-done", "done"),
}
EXAMPLES = ["LLM agents 2026", "CRISPR gene editing", "Fusion energy progress"]


def step_card_html(num, title, state, desc):
    label, status_cls, card_cls = STATUS[state]
    return (
        f'<div class="step-card {card_cls}">'
        f'<div class="step-header">'
        f'<span class="step-num">{num}</span>'
        f'<span class="step-title">{title}</span>'
        f'<span class="step-status {status_cls}">{label}</span>'
        f'</div>'
        f'<div class="step-desc">{desc}</div>'
        f'</div>'
    )


def to_text(result) -> str:
    return result if isinstance(result, str) else getattr(result, "content", str(result))


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")[:40] or "report"


def set_topic(value: str):
    st.session_state.topic_input = value


st.session_state.setdefault("results", {})
st.session_state.setdefault("last_topic", "")


# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <div class="hero-eyebrow">Multi-Agent AI System</div>
    <h1>Research<span>Mind</span></h1>
    <p class="hero-sub">
        Four specialized AI agents collaborate: searching, scraping, writing,
        and critiquing, to deliver a polished research report on any topic.
    </p>
</div>
<div class="divider"></div>
""", unsafe_allow_html=True)


# ── Layout ────────────────────────────────────────────────────────────────────
col_input, _, col_pipeline = st.columns([5, 0.5, 4])

with col_input:
    with st.container(key="input_card"):
        topic = st.text_input(
            "Research Topic",
            placeholder="e.g. Quantum computing breakthroughs in 2026",
            key="topic_input",
        )
        run_btn = st.button("⚡  Run Research Pipeline", type="primary")

    st.markdown('<div class="try-label">TRY →</div>', unsafe_allow_html=True)
    chip_cols = st.columns(len(EXAMPLES))
    for chip_col, ex in zip(chip_cols, EXAMPLES):
        chip_col.button(ex, key=f"chip_{ex}", on_click=set_topic, args=(ex,))

with col_pipeline:
    st.markdown('<div class="section-heading">Pipeline</div>', unsafe_allow_html=True)
    placeholders = {key: st.empty() for key, *_ in STEPS}


def paint(states: dict):
    for key, num, title, desc in STEPS:
        placeholders[key].markdown(step_card_html(num, title, states[key], desc), unsafe_allow_html=True)


def states_from_results() -> dict:
    return {key: ("done" if key in st.session_state.results else "waiting") for key, *_ in STEPS}


paint(states_from_results())


# ── Pipeline ──────────────────────────────────────────────────────────────────
def run_pipeline(topic_val: str):
    results = {}
    st.session_state.results = results
    st.session_state.last_topic = topic_val
    states = {key: "waiting" for key, *_ in STEPS}

    def mark(key, state):
        states[key] = state
        paint(states)

    mark("search", "running")
    sr = build_search_agent().invoke({
        "messages": [("user", f"Find recent, reliable and detailed information about: {topic_val}")]
    })
    results["search"] = to_text(sr["messages"][-1].content)
    mark("search", "done")

    mark("reader", "running")
    rr = build_reader_agent().invoke({
        "messages": [("user",
            f"Based on the following search results about '{topic_val}', "
            f"pick the most relevant URL and scrape it for deeper content.\n\n"
            f"Search Results:\n{results['search'][:800]}")]
    })
    results["reader"] = to_text(rr["messages"][-1].content)
    mark("reader", "done")

    mark("writer", "running")
    combined = f"SEARCH RESULTS:\n{results['search']}\n\nDETAILED SCRAPED CONTENT:\n{results['reader']}"
    results["writer"] = to_text(writer_chain.invoke({"topic": topic_val, "research": combined}))
    mark("writer", "done")

    mark("critic", "running")
    results["critic"] = to_text(critic_chain.invoke({"report": results["writer"]}))
    mark("critic", "done")


if run_btn:
    if not topic.strip():
        col_input.warning("Please enter a research topic first.")
    else:
        try:
            with col_input:
                with st.spinner("Agents are working. This can take a minute…"):
                    run_pipeline(topic.strip())
        except Exception as e:
            paint(states_from_results())
            col_input.error(f"Pipeline failed: {e}")


# ── Results ───────────────────────────────────────────────────────────────────
r = st.session_state.results

if r:
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="section-heading">Results · {st.session_state.last_topic}</div>',
        unsafe_allow_html=True,
    )

    if "search" in r:
        with st.expander("🔍 Search Results (raw)", expanded=False):
            st.markdown(r["search"])

    if "reader" in r:
        with st.expander("📄 Scraped Content (raw)", expanded=False):
            st.markdown(r["reader"])

    if "writer" in r:
        with st.container(key="report_panel"):
            st.markdown('<div class="panel-label orange">📝 Final Research Report</div>', unsafe_allow_html=True)
            st.markdown(r["writer"])
        st.download_button(
            label="⬇  Download Report (.md)",
            data=r["writer"],
            file_name=f"research_report_{slugify(st.session_state.last_topic)}.md",
            mime="text/markdown",
        )

    if "critic" in r:
        with st.container(key="feedback_panel"):
            st.markdown('<div class="panel-label green">🧐 Critic Feedback</div>', unsafe_allow_html=True)
            st.markdown(r["critic"])


st.markdown("""
<div class="notice">
    ResearchMind · Powered by LangChain multi-agent pipeline · Built with Streamlit
</div>
""", unsafe_allow_html=True)
