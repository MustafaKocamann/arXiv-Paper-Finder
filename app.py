# ============================================================
# app.py — arXiv Paper Finder | Streamlit Interface
# Design philosophy: Dieter Rams' 10 Principles of Good Design
#   1. Innovative  2. Useful       3. Aesthetic    4. Understandable
#   5. Unobtrusive 6. Honest       7. Long-lasting 8. Thorough
#   9. Eco-minded  10. As little design as possible
# ============================================================

import streamlit as st
import asyncio
import json
import os
from dotenv import load_dotenv

load_dotenv()

# ── Page config (must be the FIRST Streamlit call) ───────────
st.set_page_config(
    page_title="arXiv Paper Finder",
    page_icon="◈",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ── Import agents ─────────────────────────────────────────────
try:
    from agent import arxiv_researcher_agent, summarizer_agent
    from autogen_agentchat.teams import RoundRobinGroupChat
    READY = True
    IMPORT_ERROR = None
except Exception as e:
    READY = False
    IMPORT_ERROR = str(e)

# ── CSS ───────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:ital,wght@0,300;0,400;0,500;0,600;1,300&family=IBM+Plex+Sans:wght@300;400;500&display=swap');

/* ── Base ── */
.stApp {
    background-color: #080808;
    font-family: 'IBM Plex Mono', monospace;
}

/* ── Hide Streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }
.stDeployButton { display: none !important; }
[data-testid="stToolbar"] { display: none !important; }

/* ── Layout ── */
.block-container {
    padding-top: 3.5rem !important;
    padding-bottom: 4rem !important;
    max-width: 760px !important;
}

/* ── Keyframes ── */
@keyframes fadeInUp {
    from { opacity: 0; transform: translateY(14px); }
    to   { opacity: 1; transform: translateY(0); }
}
@keyframes fadeIn {
    from { opacity: 0; }
    to   { opacity: 1; }
}
@keyframes scanBar {
    0%   { transform: translateX(-100%); }
    100% { transform: translateX(500%); }
}
@keyframes pulse {
    0%, 100% { opacity: 1; }
    50%       { opacity: 0.35; }
}

/* ── Header typography ── */
.app-wordmark {
    font-size: 0.65rem;
    font-weight: 500;
    letter-spacing: 0.3em;
    text-transform: uppercase;
    color: #B8821E;
    animation: fadeIn 0.7s ease both;
    margin-bottom: 0.6rem;
}
.app-title {
    font-size: 2.6rem;
    font-weight: 300;
    color: #E0DAD0;
    letter-spacing: -0.04em;
    line-height: 1.05;
    animation: fadeInUp 0.55s ease 0.1s both;
    margin: 0;
}
.app-meta {
    font-size: 0.68rem;
    color: #2E2A26;
    letter-spacing: 0.06em;
    animation: fadeInUp 0.55s ease 0.2s both;
    margin-top: 0.5rem;
}
.app-rule {
    border: none;
    border-top: 1px solid #141210;
    margin: 2.5rem 0 2rem;
}

/* ── Input ── */
.stTextInput label {
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 0.65rem !important;
    letter-spacing: 0.2em !important;
    text-transform: uppercase !important;
    color: #3A3530 !important;
}
.stTextInput > div > div > input {
    background: #0D0D0D !important;
    border: 1px solid #1E1C18 !important;
    border-radius: 2px !important;
    color: #E0DAD0 !important;
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 0.95rem !important;
    padding: 0.85rem 1.1rem !important;
    transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
}
.stTextInput > div > div > input:focus {
    border-color: #C8922A !important;
    box-shadow: 0 0 0 2px rgba(200, 146, 42, 0.07) !important;
    outline: none !important;
}
.stTextInput > div > div > input::placeholder {
    color: #252018 !important;
    font-style: italic;
}

/* ── Button ── */
.stButton > button {
    background: #C8922A !important;
    color: #080808 !important;
    border: none !important;
    border-radius: 2px !important;
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 0.68rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.2em !important;
    text-transform: uppercase !important;
    padding: 0.72rem 1.5rem !important;
    width: 100% !important;
    transition: background 0.15s ease, transform 0.1s ease !important;
    margin-top: 0.5rem !important;
}
.stButton > button:hover {
    background: #DDA840 !important;
    transform: translateY(-1px) !important;
}
.stButton > button:active {
    background: #A87020 !important;
    transform: translateY(0) !important;
}
.stButton > button:disabled {
    background: #161410 !important;
    color: #2E2820 !important;
    transform: none !important;
    cursor: not-allowed !important;
}

/* ── Agent status cards ── */
.status-idle {
    background: #0C0B09;
    border: 1px solid #181614;
    border-left: 2px solid #1E1C18;
    padding: 0.85rem 1.1rem;
    margin: 0.4rem 0;
    font-size: 0.75rem;
    color: #2E2A26;
    animation: fadeInUp 0.4s ease both;
}
.status-active {
    background: #0D0C09;
    border: 1px solid #2A2218;
    border-left: 2px solid #C8922A;
    padding: 0.85rem 1.1rem;
    margin: 0.4rem 0;
    font-size: 0.75rem;
    color: #C8922A;
    animation: pulse 1.6s ease infinite;
    position: relative;
    overflow: hidden;
}
.status-active::after {
    content: '';
    position: absolute;
    inset: 0;
    background: linear-gradient(90deg, transparent 0%, rgba(200,146,42,0.06) 50%, transparent 100%);
    animation: scanBar 2.2s ease-in-out infinite;
    pointer-events: none;
}
.status-done {
    background: #090C09;
    border: 1px solid #161C14;
    border-left: 2px solid #3A5C32;
    padding: 0.85rem 1.1rem;
    margin: 0.4rem 0;
    font-size: 0.75rem;
    color: #3A5C32;
    animation: fadeInUp 0.3s ease both;
}

/* ── Result section ── */
.result-label {
    font-size: 0.62rem;
    letter-spacing: 0.25em;
    text-transform: uppercase;
    color: #2E2A26;
    margin-bottom: 1.25rem;
    animation: fadeIn 0.5s ease both;
}

/* ── Markdown content overrides ── */
[data-testid="stMarkdownContainer"] {
    animation: fadeInUp 0.65s ease both;
}
[data-testid="stMarkdownContainer"] h1 {
    font-size: 1.3rem !important;
    font-weight: 400 !important;
    color: #E0DAD0 !important;
    letter-spacing: -0.02em !important;
    border-bottom: 1px solid #141210 !important;
    padding-bottom: 0.6rem !important;
    margin-bottom: 1rem !important;
}
[data-testid="stMarkdownContainer"] h2 {
    font-size: 0.9rem !important;
    font-weight: 500 !important;
    color: #C8922A !important;
    letter-spacing: 0.06em !important;
    text-transform: uppercase !important;
    margin-top: 1.75rem !important;
    margin-bottom: 0.75rem !important;
}
[data-testid="stMarkdownContainer"] h3 {
    font-size: 0.82rem !important;
    font-weight: 400 !important;
    color: #7A7060 !important;
    letter-spacing: 0.08em !important;
    margin-top: 1.25rem !important;
}
[data-testid="stMarkdownContainer"] p {
    font-family: 'IBM Plex Sans', sans-serif !important;
    font-size: 0.88rem !important;
    color: #7A7060 !important;
    line-height: 1.85 !important;
    margin-bottom: 0.75rem !important;
}
[data-testid="stMarkdownContainer"] li {
    font-family: 'IBM Plex Sans', sans-serif !important;
    font-size: 0.87rem !important;
    color: #6A6050 !important;
    line-height: 1.85 !important;
    margin-bottom: 0.9rem !important;
    padding-left: 0.25rem !important;
}
[data-testid="stMarkdownContainer"] strong {
    color: #C8B898 !important;
    font-weight: 500 !important;
}
[data-testid="stMarkdownContainer"] em {
    color: #5A5448 !important;
}
[data-testid="stMarkdownContainer"] a {
    color: #C8922A !important;
    text-decoration: none !important;
    border-bottom: 1px solid rgba(200, 146, 42, 0.2) !important;
    transition: border-color 0.15s ease !important;
}
[data-testid="stMarkdownContainer"] a:hover {
    border-bottom-color: #C8922A !important;
}
[data-testid="stMarkdownContainer"] code {
    background: #111008 !important;
    color: #C8922A !important;
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 0.8rem !important;
    padding: 0.15em 0.45em !important;
    border-radius: 2px !important;
    border: 1px solid #1E1C14 !important;
}

/* ── Expander (raw JSON) ── */
details > summary {
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 0.68rem !important;
    letter-spacing: 0.12em !important;
    color: #2E2A26 !important;
    background: #0C0C0A !important;
    border: 1px solid #181614 !important;
    padding: 0.6rem 0.9rem !important;
    cursor: pointer !important;
    border-radius: 2px !important;
}
details > summary:hover {
    color: #4A4538 !important;
    border-color: #242018 !important;
}
[data-testid="stExpander"] {
    border: none !important;
    background: transparent !important;
}

/* ── Spinner ── */
.stSpinner > div {
    border-color: #C8922A transparent transparent transparent !important;
}

/* ── Error/info ── */
.stAlert {
    background: #0C0908 !important;
    border: 1px solid #2A1810 !important;
    border-radius: 2px !important;
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 0.78rem !important;
}

/* ── JSON display ── */
.stJson {
    background: #0A0A08 !important;
    border: 1px solid #181614 !important;
    border-radius: 2px !important;
    font-size: 0.78rem !important;
}
</style>
""", unsafe_allow_html=True)


# ── Async helpers ─────────────────────────────────────────────

async def _collect_messages(topic: str) -> list[dict]:
    """Run the multi-agent pipeline and collect all messages."""
    team = RoundRobinGroupChat(
        participants=[arxiv_researcher_agent, summarizer_agent],
        max_turns=2,
    )
    task = (
        f"Conduct a literature review on the topic: '{topic}'. "
        f"Search arXiv and retrieve the most relevant papers."
    )
    messages = []
    async for msg in team.run_stream(task=task):
        if hasattr(msg, "source") and hasattr(msg, "content"):
            messages.append({
                "source":  msg.source,
                "content": msg.content,
            })
    return messages


def run_async(coro):
    """Safely execute an async coroutine from synchronous Streamlit context."""
    try:
        return asyncio.run(coro)
    except RuntimeError:
        # Fallback: create a fresh loop if one is already running
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            return loop.run_until_complete(coro)
        finally:
            loop.close()


# ── Session state defaults ────────────────────────────────────
for key, default in [
    ("messages", None),
    ("last_topic", ""),
    ("running", False),
]:
    if key not in st.session_state:
        st.session_state[key] = default


# ── Header ───────────────────────────────────────────────────
st.markdown("""
<p class="app-wordmark">◈ &nbsp; arXiv Intelligence</p>
<h1 class="app-title">Paper<br>Finder</h1>
<hr class="app-rule">
""", unsafe_allow_html=True)


# ── Agent init guard ──────────────────────────────────────────
if not READY:
    st.error(f"Agent initialization failed:\n\n`{IMPORT_ERROR}`")
    st.info(
        "Make sure `agent.py` is in the same directory and includes "
        "`model_info` in `OpenAIChatCompletionClient`."
    )
    st.stop()


# ── Search form ───────────────────────────────────────────────
topic = st.text_input(
    label="Research Topic",
    placeholder="e.g.  vision transformers, RL from human feedback, diffusion models...",
    key="topic_input",
)

search_clicked = st.button(
    "Search arXiv →",
    disabled=not topic.strip() or st.session_state.running,
)

st.markdown("<hr class='app-rule'>", unsafe_allow_html=True)


# ── Pipeline execution ────────────────────────────────────────
if search_clicked and topic.strip():
    st.session_state.running  = True
    st.session_state.messages = None
    clean_topic = topic.strip()

    # ── Status placeholder
    ph = st.empty()

    ph.markdown("""
    <div class="status-active">
        ◈ &nbsp; RESEARCHER AGENT &nbsp;—&nbsp; querying arXiv...
    </div>
    <div class="status-idle">
        ○ &nbsp; SUMMARIZER AGENT &nbsp;—&nbsp; waiting
    </div>
    """, unsafe_allow_html=True)

    try:
        with st.spinner(""):
            msgs = run_async(_collect_messages(clean_topic))

        ph.markdown("""
        <div class="status-done">
            ✓ &nbsp; RESEARCHER AGENT &nbsp;—&nbsp; papers retrieved
        </div>
        <div class="status-done">
            ✓ &nbsp; SUMMARIZER AGENT &nbsp;—&nbsp; review generated
        </div>
        """, unsafe_allow_html=True)

        st.session_state.messages   = msgs
        st.session_state.last_topic = clean_topic

    except Exception as e:
        ph.empty()
        st.error(f"Pipeline error: {e}")

    finally:
        st.session_state.running = False


# ── Results display ───────────────────────────────────────────
if st.session_state.messages:
    msgs = st.session_state.messages

    summary_content    = next(
        (m["content"] for m in msgs if m["source"] == "summarizer_agent"), None
    )
    researcher_content = next(
        (m["content"] for m in msgs if m["source"] == "arxiv_search_agent"), None
    )

    if summary_content:
        st.markdown(
            f'<p class="result-label">'
            f'Literature Review &nbsp;/&nbsp; {st.session_state.last_topic}'
            f'</p>',
            unsafe_allow_html=True,
        )
        st.markdown(summary_content)

    else:
        st.warning("Summarizer returned no content. Check agent logs.")

    if researcher_content:
     with st.expander("◈  Raw researcher output (JSON)"):
        if isinstance(researcher_content, (list, dict)):
            # AutoGen already returned a Python object — no parsing needed
            st.json(researcher_content)
        else:
            try:
                st.json(json.loads(researcher_content))
            except (json.JSONDecodeError, TypeError):
                st.text(str(researcher_content))