import os
import re
import time
from datetime import datetime

import streamlit as st

from agents.research_crew import run_research
from config import APP_ICON, APP_TITLE, DEFAULT_PROVIDER, DEPTH_RESULTS, PROVIDERS

st.set_page_config(page_title=APP_TITLE, page_icon=APP_ICON, layout="wide")

CSS = """
<style>
html, body, [class*="css"] { font-family: 'Inter', 'Segoe UI', sans-serif; }

.hero {
    background: linear-gradient(135deg, #4f46e5 0%, #06b6d4 100%);
    padding: 2rem 2.2rem;
    border-radius: 18px;
    color: #ffffff;
    margin-bottom: 1.5rem;
    box-shadow: 0 10px 30px rgba(79, 70, 229, 0.25);
}
.hero h1 { margin: 0; font-size: 2.2rem; font-weight: 700; color: #ffffff; }
.hero p  { margin: 0.4rem 0 0; opacity: 0.92; font-size: 1.05rem; color: #ffffff; }

.stButton > button[kind="primary"] {
    border-radius: 10px;
    background: linear-gradient(135deg, #4f46e5, #06b6d4);
    border: none;
    color: #ffffff;
    font-weight: 600;
    padding: 0.55rem 1.2rem;
}
.stButton > button[kind="primary"]:hover { opacity: 0.92; color: #ffffff; }

.stTabs [data-baseweb="tab-list"] { gap: 0.5rem; }
.stTabs [data-baseweb="tab"] {
    border-radius: 10px 10px 0 0;
    padding: 0.5rem 1rem;
}

div[data-testid="stMetric"] {
    background: rgba(128, 128, 128, 0.08);
    border: 1px solid rgba(128, 128, 128, 0.18);
    border-radius: 14px;
    padding: 0.9rem 1.1rem;
}

.empty-state {
    text-align: center;
    padding: 3rem 1rem;
    border: 2px dashed rgba(79, 70, 229, 0.35);
    border-radius: 18px;
    color: inherit;
    opacity: 0.85;
}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

if "history" not in st.session_state:
    st.session_state.history = []
if "current" not in st.session_state:
    st.session_state.current = None

st.markdown(
    f"""
    <div class="hero">
        <h1>{APP_ICON} {APP_TITLE}</h1>
        <p>Enter any topic. An AI research agent searches DuckDuckGo and writes a sourced report.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------- Sidebar ----------------
with st.sidebar:
    st.markdown("### ⚙️ Settings")
    provider_names = list(PROVIDERS.keys())
    default_index = provider_names.index(DEFAULT_PROVIDER) if DEFAULT_PROVIDER in provider_names else 0
    provider = st.selectbox("LLM provider", provider_names, index=default_index)
    provider_cfg = PROVIDERS[provider]

    model = st.selectbox("Model", provider_cfg["models"])
    api_key = st.text_input(
        provider_cfg["key_label"],
        value=os.getenv(provider_cfg["env_key"], ""),
        type="password",
        help="Loaded from your .env file if present. You can override it for this session.",
    )
    depth = st.select_slider("Research depth", options=list(DEPTH_RESULTS.keys()), value="Standard")

    st.divider()
    st.markdown("### 🕘 Recent reports")
    if st.session_state.history:
        for item in st.session_state.history[:5]:
            label = item["topic"] if len(item["topic"]) <= 40 else item["topic"][:37] + "..."
            if st.button(label, key=f"hist_{item['id']}"):
                st.session_state.current = item
    else:
        st.caption("Your generated reports will appear here.")

# ---------------- Main input ----------------
col_input, col_button = st.columns([4, 1])
with col_input:
    topic = st.text_input(
        "Research topic",
        placeholder="e.g. Solid-state batteries: progress and challenges",
        label_visibility="collapsed",
    )
with col_button:
    run_clicked = st.button("🚀 Generate report", type="primary", use_container_width=True)

# ---------------- Run the agent ----------------
if run_clicked:
    if not topic.strip():
        st.warning("Please enter a research topic first.")
    elif not api_key.strip():
        st.error(f"Add your {provider_cfg['key_label']} in the sidebar or in your .env file.")
    else:
        started = time.time()
        report = None
        with st.status("🔎 The agent is researching your topic…", expanded=True) as status:
            st.write("• Searching DuckDuckGo from several angles")
            st.write("• Reading results and drafting the report")
            try:
                report = run_research(
                    topic=topic.strip(),
                    model=model,
                    api_key=api_key.strip(),
                    max_results=DEPTH_RESULTS[depth],
                )
                status.update(
                    label=f"Report ready in {time.time() - started:.0f}s",
                    state="complete",
                    expanded=False,
                )
            except Exception as exc:
                status.update(label="Research failed", state="error")
                st.error(f"{type(exc).__name__}: {exc}")

        if report:
            entry = {
                "id": int(time.time() * 1000),
                "topic": topic.strip(),
                "report": report,
                "model": model,
                "created": datetime.now().strftime("%b %d, %H:%M"),
            }
            st.session_state.history.insert(0, entry)
            st.session_state.current = entry

# ---------------- Show results ----------------
current = st.session_state.current

if current:
    word_count = len(current["report"].split())
    m1, m2, m3 = st.columns(3)
    m1.metric("Words", f"{word_count:,}")
    m2.metric("Model", current["model"].split("/")[-1])
    m3.metric("Generated", current["created"])

    st.markdown("")
    tab_report, tab_markdown = st.tabs(["📄 Report", "📝 Markdown source"])
    with tab_report:
        st.markdown(current["report"])
    with tab_markdown:
        st.code(current["report"], language="markdown")

    safe_name = re.sub(r"[^a-zA-Z0-9]+", "_", current["topic"]).strip("_")[:50] or "report"
    st.download_button(
        "⬇️ Download report (.md)",
        data=current["report"],
        file_name=f"{safe_name}.md",
        mime="text/markdown",
    )
else:
    st.markdown(
        """
        <div class="empty-state">
            <h3>Ready when you are</h3>
            <p>Try a topic like <em>"Impact of AI on renewable energy grids"</em>
            or <em>"History and future of quantum computing"</em>.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
