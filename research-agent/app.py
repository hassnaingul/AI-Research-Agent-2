import os
import re
import time
from datetime import datetime

import streamlit as st

from agents.research_crew import run_research
from config import API_KEY_ENV, APP_ICON, APP_TITLE, DEPTH_RESULTS, MODEL

st.set_page_config(
    page_title=APP_TITLE,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

CSS = """
<style>
html, body, [class*="css"] { font-family: 'Inter', 'Segoe UI', sans-serif; }

.hero {
    background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 50%, #06b6d4 100%);
    padding: 2.2rem 2.4rem;
    border-radius: 20px;
    color: #ffffff;
    margin-bottom: 1.4rem;
    box-shadow: 0 12px 32px rgba(79, 70, 229, 0.28);
}
.hero h1 { margin: 0; font-size: 2.4rem; font-weight: 700; color: #ffffff; letter-spacing: -0.02em; }
.hero p  { margin: 0.5rem 0 0; opacity: 0.93; font-size: 1.08rem; color: #ffffff; }

.steps { display: grid; grid-template-columns: repeat(3, 1fr); gap: 0.9rem; margin-bottom: 1.4rem; }
.step {
    background: rgba(128, 128, 128, 0.08);
    border: 1px solid rgba(128, 128, 128, 0.18);
    border-radius: 16px;
    padding: 1rem 1.1rem;
}
.step .num {
    display: inline-flex; align-items: center; justify-content: center;
    width: 28px; height: 28px; border-radius: 50%;
    background: linear-gradient(135deg, #4f46e5, #06b6d4);
    color: #ffffff; font-weight: 700; font-size: 0.9rem; margin-bottom: 0.5rem;
}
.step h4 { margin: 0.2rem 0; font-size: 1rem; }
.step p  { margin: 0; opacity: 0.75; font-size: 0.9rem; }

.stButton > button[kind="primary"] {
    border-radius: 12px;
    background: linear-gradient(135deg, #4f46e5, #06b6d4);
    border: none;
    color: #ffffff;
    font-weight: 600;
    padding: 0.6rem 1.2rem;
    box-shadow: 0 6px 18px rgba(79, 70, 229, 0.25);
}
.stButton > button[kind="primary"]:hover { opacity: 0.92; color: #ffffff; }

.stTabs [data-baseweb="tab-list"] { gap: 0.5rem; }
.stTabs [data-baseweb="tab"] { border-radius: 10px 10px 0 0; padding: 0.5rem 1rem; }

div[data-testid="stMetric"] {
    background: rgba(128, 128, 128, 0.08);
    border: 1px solid rgba(128, 128, 128, 0.18);
    border-radius: 14px;
    padding: 0.9rem 1.1rem;
}

.empty-state {
    text-align: center;
    padding: 2.8rem 1rem;
    border: 2px dashed rgba(79, 70, 229, 0.35);
    border-radius: 20px;
    opacity: 0.9;
}

@media (max-width: 800px) {
    .steps { grid-template-columns: 1fr; }
}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


def get_api_key() -> str:
    """Read the API key from Streamlit Secrets first, then from the environment."""
    try:
        if API_KEY_ENV in st.secrets:
            return str(st.secrets[API_KEY_ENV]).strip()
    except Exception:
        pass
    return os.getenv(API_KEY_ENV, "").strip()


if "history" not in st.session_state:
    st.session_state.history = []
if "current" not in st.session_state:
    st.session_state.current = None

# ---------------- Sidebar ----------------
with st.sidebar:
    st.markdown(f"## {APP_ICON} {APP_TITLE}")
    st.markdown("##### ⚙️ Settings")
    depth = st.select_slider(
        "Research depth",
        options=list(DEPTH_RESULTS.keys()),
        value="Standard",
        help="Deeper research checks more sources. It produces a richer report but takes longer.",
    )

    st.divider()
    st.markdown("##### 🕘 Recent reports")
    if st.session_state.history:
        for item in st.session_state.history[:6]:
            label = item["topic"] if len(item["topic"]) <= 38 else item["topic"][:35] + "..."
            if st.button(label, key=f"hist_{item['id']}", use_container_width=True):
                st.session_state.current = item
    else:
        st.caption("Your generated reports will appear here.")

# ---------------- Hero and steps ----------------
st.markdown(
    f"""
    <div class="hero">
        <h1>{APP_ICON} {APP_TITLE}</h1>
        <p>Turn any topic into a clear, sourced research report in minutes.</p>
    </div>
    <div class="steps">
        <div class="step">
            <span class="num">1</span>
            <h4>Enter a topic</h4>
            <p>Ask about any subject, trend or question.</p>
        </div>
        <div class="step">
            <span class="num">2</span>
            <h4>The agent searches</h4>
            <p>It looks across the web from several angles.</p>
        </div>
        <div class="step">
            <span class="num">3</span>
            <h4>Get your report</h4>
            <p>Read it here or download it as Markdown.</p>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------- Topic input ----------------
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
    api_key = get_api_key()
    if not topic.strip():
        st.warning("Please enter a research topic first.")
    elif not api_key:
        st.error(
            "The API key is not configured yet. Add it under Settings → Secrets "
            f"as {API_KEY_ENV}, then reboot the app."
        )
    else:
        started = time.time()
        report = None
        with st.status("🔎 Researching your topic…", expanded=True) as status:
            st.write("• Searching the web from several angles")
            st.write("• Reading the results and drafting your report")
            try:
                report = run_research(
                    topic=topic.strip(),
                    model=MODEL,
                    api_key=api_key,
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
                "depth": depth,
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
    m2.metric("Research depth", current["depth"])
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
            <p>Try <em>"Impact of AI on renewable energy grids"</em>
            or <em>"History and future of quantum computing"</em>.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
