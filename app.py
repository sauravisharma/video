import os
import uuid
from pathlib import Path
from urllib.parse import urlparse

import streamlit as st
from dotenv import load_dotenv

from main import run_pipeline
from core.rag_engine import ask_question

load_dotenv()

# ============================================================
# PAGE CONFIG
# ============================================================
st.set_page_config(
    page_title="VidyAI | Video Intelligence",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

APP_NAME = "VidyAI"
DOWNLOAD_DIR = Path("downloads")
DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)

# ============================================================
# STYLING
# ============================================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

    :root {
        --bg: #090d18;
        --panel: #111827;
        --panel-soft: #151f31;
        --border: #273449;
        --accent: #8b5cf6;
        --accent2: #6366f1;
        --text: #f8fafc;
        --muted: #9aa9bd;
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    .stApp {
        color: var(--text);
        background:
            radial-gradient(ellipse at 78% 0%, rgba(91, 52, 166, .20), transparent 34%),
            var(--bg);
    }

    [data-testid="stHeader"] { background: transparent; }
    #MainMenu, footer { visibility: hidden; }

    .block-container {
        max-width: 1420px;
        padding-top: 2.1rem;
        padding-bottom: 3rem;
    }

    [data-testid="stSidebar"] {
        background: #0d1422;
        border-right: 1px solid var(--border);
    }

    [data-testid="stSidebar"] > div:first-child {
        padding-top: 1.5rem;
    }

    .brand {
        display: flex;
        align-items: center;
        gap: 11px;
        font-size: 23px;
        font-weight: 800;
        letter-spacing: -.7px;
        color: #f8fafc;
        margin-bottom: 4px;
    }

    .brand-icon {
        display: inline-flex;
        width: 38px;
        height: 38px;
        align-items: center;
        justify-content: center;
        border-radius: 12px;
        background: linear-gradient(135deg, #6366f1, #a855f7);
        box-shadow: 0 7px 24px rgba(139, 92, 246, .25);
    }

    .muted { color: var(--muted); }
    .hero-title {
        color: #f8fafc;
        font-size: clamp(30px, 4vw, 43px);
        line-height: 1.12;
        letter-spacing: -1.7px;
        font-weight: 800;
        margin: 0 0 9px 0;
    }

    .hero-title span {
        background: linear-gradient(90deg, #a78bfa, #818cf8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .hero-subtitle {
        color: var(--muted);
        font-size: 15px;
        margin-bottom: 25px;
    }

    .eyebrow {
        color: #a78bfa;
        text-transform: uppercase;
        letter-spacing: 1.4px;
        font-size: 11px;
        font-weight: 800;
        margin-bottom: 8px;
    }

    .section-heading {
        color: #f8fafc;
        font-size: 20px;
        font-weight: 700;
        letter-spacing: -.4px;
        margin: 22px 0 12px 0;
    }

    .panel {
        background: linear-gradient(145deg, rgba(24, 35, 55, .96), rgba(16, 24, 39, .96));
        border: 1px solid var(--border);
        border-radius: 17px;
        padding: 20px;
        margin-bottom: 14px;
    }

    .panel-label {
        color: var(--muted);
        font-size: 12px;
        font-weight: 600;
        margin-bottom: 8px;
    }

    .panel-value {
        color: #f8fafc;
        font-size: 22px;
        font-weight: 800;
    }

    [data-testid="stMetric"] {
        background: linear-gradient(145deg, #172238, #111827);
        border: 1px solid var(--border);
        border-radius: 15px;
        padding: 17px 18px;
    }

    [data-testid="stMetricLabel"] { color: var(--muted) !important; }
    [data-testid="stMetricValue"] { color: #fff !important; font-weight: 800; }

    .stButton > button, .stDownloadButton > button {
        min-height: 43px;
        border-radius: 10px;
        font-weight: 700;
        transition: .18s ease;
    }

    .stButton > button[kind="primary"] {
        color: white;
        border: 0;
        background: linear-gradient(105deg, #6366f1, #8b5cf6);
        box-shadow: 0 7px 22px rgba(99, 102, 241, .18);
    }

    .stButton > button[kind="primary"]:hover {
        border: 0;
        filter: brightness(1.12);
        transform: translateY(-1px);
    }

    .stDownloadButton > button {
        color: #e9ddff;
        background: #1b2740;
        border: 1px solid #514078;
    }

    .stTextInput input, .stTextArea textarea,
    [data-baseweb="select"] > div {
        color: #f8fafc !important;
        background: #121d2e !important;
        border-color: #344258 !important;
        border-radius: 10px !important;
    }

    [data-testid="stFileUploader"] {
        background: #121d2e;
        border: 1px dashed #6953a8;
        border-radius: 14px;
        padding: 12px;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        border-bottom: 1px solid var(--border);
    }

    .stTabs [data-baseweb="tab"] {
        color: #b7c2d2;
        padding-left: 13px;
        padding-right: 13px;
    }

    .stTabs [aria-selected="true"] {
        color: #c4b5fd !important;
        border-bottom-color: #8b5cf6 !important;
    }

    [data-testid="stChatMessage"] {
        background: #131e30;
        border: 1px solid var(--border);
        border-radius: 14px;
        padding: 13px 15px;
        margin-bottom: 10px;
    }

    [data-testid="stChatInput"] {
        border-color: #6d55aa !important;
    }

    [data-testid="stAlert"] { border-radius: 12px; }

    hr { border-color: var(--border); }

    .status-pill {
        display: inline-block;
        padding: 5px 10px;
        border-radius: 999px;
        color: #c4b5fd;
        background: rgba(139, 92, 246, .13);
        border: 1px solid rgba(139, 92, 246, .28);
        font-size: 11px;
        font-weight: 700;
    }

    .empty-state {
        text-align: center;
        background: #111b2b;
        border: 1px dashed #344258;
        border-radius: 16px;
        padding: 34px 18px;
        color: #a9b6c9;
    }

    .empty-state strong {
        display: block;
        color: #f8fafc;
        font-size: 17px;
        margin: 8px 0 5px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ============================================================
# SESSION STATE
# ============================================================
DEFAULTS = {
    "result": None,
    "rag_chain": None,
    "chat_history": [],
    "session_id": None,
    "last_source_label": None,
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ============================================================
# HELPERS
# ============================================================
def render_header(title: str, subtitle: str, eyebrow: str = "VIDEO INTELLIGENCE"):
    st.markdown(
        f"""
        <div class="eyebrow">{eyebrow}</div>
        <div class="hero-title">{title}</div>
        <div class="hero-subtitle">{subtitle}</div>
        """,
        unsafe_allow_html=True,
    )


def render_content(content):
    """Render strings or list-like extracted content safely."""
    if content is None or content == "":
        st.caption("No content was returned for this section.")
    elif isinstance(content, (list, tuple)):
        if not content:
            st.caption("No items found.")
        else:
            for item in content:
                st.markdown(f"- {item}")
    else:
        st.markdown(str(content))


def valid_youtube_url(value: str) -> bool:
    try:
        parsed = urlparse(value.strip())
        host = (parsed.hostname or "").lower()
        return parsed.scheme in {"http", "https"} and (
            host == "youtube.com"
            or host.endswith(".youtube.com")
            or host == "youtu.be"
            or host.endswith(".youtu.be")
        )
    except Exception:
        return False


def make_report(result: dict) -> str:
    sections = [
        ("TITLE", result.get("title", "")),
        ("SUMMARY", result.get("summary", "")),
        ("ACTION ITEMS", result.get("action_items", "")),
        ("KEY DECISIONS", result.get("key_decisions", "")),
        ("OPEN QUESTIONS", result.get("open_questions", "")),
        ("TRANSCRIPT", result.get("transcript", "")),
    ]
    return "\n\n".join(
        f"{heading}\n{'=' * len(heading)}\n{value}"
        for heading, value in sections
    )


def clear_session():
    st.session_state.result = None
    st.session_state.rag_chain = None
    st.session_state.chat_history = []
    st.session_state.session_id = None
    st.session_state.last_source_label = None


# ============================================================
# SIDEBAR
# ============================================================
with st.sidebar:
    st.markdown(
        """
        <div class="brand">
            <span class="brand-icon">🎬</span>
            <span>VidyAI</span>
        </div>
        <div class="muted" style="font-size:12px; margin:5px 0 20px 2px;">
            Your personal video intelligence workspace
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()
    page = st.radio(
        "WORKSPACE",
        ["Dashboard", "Transcript", "AI Insights", "Chat with Video"],
        format_func=lambda x: {
            "Dashboard": "🏠  Dashboard",
            "Transcript": "📝  Transcript",
            "AI Insights": "✨  AI Insights",
            "Chat with Video": "💬  Chat with Video",
        }[x],
        label_visibility="visible",
    )

    st.divider()
    st.markdown("**WORKSPACE STATUS**")
    st.caption("🟢  Local application")
    st.caption("🟣  RAG session " + ("loaded" if st.session_state.rag_chain else "waiting"))
    st.caption("🔵  " + ("Video processed" if st.session_state.result else "No active video"))

    st.divider()
    if st.button("＋  New analysis", use_container_width=True):
        clear_session()
        st.rerun()

    st.caption("VidyAI · Local MVP")


# ============================================================
# DASHBOARD
# ============================================================
if page == "Dashboard":
    render_header(
        "Turn video into <span>knowledge.</span>",
        "Extract the important ideas, decisions and answers from your videos — in one workspace.",
    )

    result = st.session_state.result
    metric1, metric2, metric3 = st.columns(3)
    with metric1:
        st.metric("AI workspace", "Ready")
    with metric2:
        st.metric("Knowledge chat", "Active" if st.session_state.rag_chain else "Waiting")
    with metric3:
        st.metric("Current analysis", "Loaded" if result else "Not started")

    st.markdown('<div class="section-heading">Start a new analysis</div>', unsafe_allow_html=True)

    with st.container(border=True):
        input_method = st.radio(
            "Choose your source",
            ["YouTube link", "Upload a file"],
            horizontal=True,
            label_visibility="collapsed",
        )

        source = ""
        uploaded_file = None

        if input_method == "YouTube link":
            source = st.text_input(
                "YouTube URL",
                placeholder="Paste a public YouTube video link here...",
                help="Use a video URL that you are permitted to access.",
            )
        else:
            uploaded_file = st.file_uploader(
                "Choose an audio or video file",
                type=["mp4", "mp3", "wav", "m4a", "mov", "webm"],
                help="Supported formats: MP4, MP3, WAV, M4A, MOV and WEBM.",
            )

        left, right = st.columns([1, 2])
        with left:
            language = st.selectbox(
                "Transcript language",
                ["english", "hinglish"],
                format_func=lambda x: "English" if x == "english" else "Hinglish",
            )
        with right:
            st.caption("Processing time depends on media duration, hardware and model size.")

        process_clicked = st.button(
            "✨  Generate video insights",
            type="primary",
            use_container_width=True,
        )

    if process_clicked:
        input_source = None
        source_label = None

        if input_method == "YouTube link":
            if not source.strip():
                st.error("Paste a YouTube URL first.")
            elif not valid_youtube_url(source):
                st.error("Enter a valid YouTube URL (youtube.com or youtu.be).")
            else:
                input_source = source.strip()
                source_label = source.strip()
        else:
            if uploaded_file is None:
                st.error("Choose an audio or video file first.")
            else:
                extension = Path(uploaded_file.name).suffix.lower()
                saved_path = DOWNLOAD_DIR / f"{uuid.uuid4().hex}{extension}"
                try:
                    saved_path.write_bytes(uploaded_file.getvalue())
                    input_source = str(saved_path)
                    source_label = uploaded_file.name
                except OSError as exc:
                    st.error(f"Could not save the uploaded file: {exc}")

        if input_source:
            try:
                with st.status("Analyzing your video… this can take a few minutes.", expanded=True) as status:
                    st.write("Extracting audio, transcribing, generating insights and preparing video chat.")
                    new_result = run_pipeline(input_source, language)

                    if not isinstance(new_result, dict):
                        raise TypeError("run_pipeline() did not return a dictionary.")

                    required_keys = [
                        "title", "transcript", "summary", "action_items",
                        "key_decisions", "open_questions", "rag_chain",
                    ]
                    missing = [key for key in required_keys if key not in new_result]
                    if missing:
                        raise KeyError(f"Pipeline result is missing: {', '.join(missing)}")

                    st.session_state.result = new_result
                    st.session_state.rag_chain = new_result["rag_chain"]
                    st.session_state.chat_history = []
                    st.session_state.session_id = str(uuid.uuid4())
                    st.session_state.last_source_label = source_label

                    status.update(
                        label="Analysis completed successfully",
                        state="complete",
                        expanded=False,
                    )

                st.success("Your video insights are ready.")
                st.rerun()

            except Exception as exc:
                st.error(f"Processing failed: {exc}")
                st.caption("Check the VS Code terminal for the full traceback.")

    # Latest analysis preview
    if st.session_state.result:
        result = st.session_state.result
        st.markdown('<div class="section-heading">Latest analysis</div>', unsafe_allow_html=True)
        st.markdown(f"### 🎬 {result.get('title') or 'Untitled video'}")
        if st.session_state.last_source_label:
            st.caption(f"Source: {st.session_state.last_source_label}")

        summary_col, action_col = st.columns(2)
        with summary_col:
            with st.container(border=True):
                st.markdown("#### ✨ Summary")
                render_content(result.get("summary"))
        with action_col:
            with st.container(border=True):
                st.markdown("#### ✅ Action items")
                render_content(result.get("action_items"))

        decision_col, question_col = st.columns(2)
        with decision_col:
            with st.container(border=True):
                st.markdown("#### 🔑 Key decisions")
                render_content(result.get("key_decisions"))
        with question_col:
            with st.container(border=True):
                st.markdown("#### ❓ Open questions")
                render_content(result.get("open_questions"))

        st.download_button(
            "⬇️  Download complete analysis",
            data=make_report(result),
            file_name="vidyai_analysis.txt",
            mime="text/plain",
        )
    else:
        st.markdown(
            """
            <div class="empty-state">
                <div style="font-size:30px;">✦</div>
                <strong>Your next video starts here</strong>
                Add a YouTube link or upload a media file to generate a transcript,
                summary, action items and an interactive knowledge chat.
            </div>
            """,
            unsafe_allow_html=True,
        )


# ============================================================
# TRANSCRIPT
# ============================================================
elif page == "Transcript":
    render_header(
        "Video transcript",
        "Read, search and export the text extracted from your video.",
        "YOUR CONTENT",
    )

    result = st.session_state.result
    if not result:
        st.info("Process a video from the Dashboard to view its transcript.")
    else:
        transcript = str(result.get("transcript") or "")
        st.markdown(f"### {result.get('title') or 'Untitled video'}")
        st.caption(f"{len(transcript.split()):,} words · {len(transcript):,} characters")

        search_term = st.text_input("Search transcript", placeholder="Find a word or phrase…")
        if search_term:
            count = transcript.lower().count(search_term.lower())
            st.caption(f"{count} matching occurrence(s) found. Search highlights are not applied to the text view.")

        st.text_area(
            "Transcript",
            value=transcript,
            height=480,
            label_visibility="collapsed",
        )

        st.download_button(
            "⬇️  Download transcript (.txt)",
            data=transcript,
            file_name="video_transcript.txt",
            mime="text/plain",
        )


# ============================================================
# AI INSIGHTS
# ============================================================
elif page == "AI Insights":
    render_header(
        "AI-generated insights",
        "The key information extracted from your video, organized for quick review.",
        "INTELLIGENCE",
    )

    result = st.session_state.result
    if not result:
        st.info("Process a video from the Dashboard to generate AI insights.")
    else:
        st.markdown(f"### 🎬 {result.get('title') or 'Untitled video'}")

        summary_tab, actions_tab, decisions_tab, questions_tab = st.tabs(
            ["✨ Summary", "✅ Action items", "🔑 Key decisions", "❓ Open questions"]
        )

        with summary_tab:
            with st.container(border=True):
                render_content(result.get("summary"))
            st.download_button(
                "⬇️  Download summary",
                data=str(result.get("summary") or ""),
                file_name="video_summary.txt",
                mime="text/plain",
                key="download_summary",
            )

        with actions_tab:
            with st.container(border=True):
                render_content(result.get("action_items"))

        with decisions_tab:
            with st.container(border=True):
                render_content(result.get("key_decisions"))

        with questions_tab:
            with st.container(border=True):
                render_content(result.get("open_questions"))

        st.divider()
        st.download_button(
            "⬇️  Export all insights",
            data=make_report(result),
            file_name="video_insights.txt",
            mime="text/plain",
            key="download_all_insights",
        )


# ============================================================
# CHAT WITH VIDEO
# ============================================================
elif page == "Chat with Video":
    render_header(
        "Chat with your video",
        "Ask questions about the processed content and explore its knowledge.",
        "RAG KNOWLEDGE ASSISTANT",
    )

    if st.session_state.rag_chain is None:
        st.markdown(
            """
            <div class="empty-state">
                <div style="font-size:30px;">💬</div>
                <strong>No video loaded yet</strong>
                Process a video first. Your RAG knowledge session will appear here.
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.caption(f"Currently chatting about: {st.session_state.result.get('title', 'Processed video')}")

        for message in st.session_state.chat_history:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        question = st.chat_input("Ask a question about this video…")
        if question and question.strip():
            st.session_state.chat_history.append(
                {"role": "user", "content": question.strip()}
            )

            with st.chat_message("user"):
                st.markdown(question.strip())

            with st.chat_message("assistant"):
                with st.spinner("Searching the video knowledge…"):
                    try:
                        answer = ask_question(
                            st.session_state.rag_chain,
                            question.strip(),
                        )
                        answer_text = str(answer)
                        st.markdown(answer_text)
                        st.session_state.chat_history.append(
                            {"role": "assistant", "content": answer_text}
                        )
                    except Exception as exc:
                        error_text = f"Chat failed: {exc}"
                        st.error(error_text)
                        st.session_state.chat_history.append(
                            {"role": "assistant", "content": error_text}
                        )

        if st.session_state.chat_history:
            st.download_button(
                "⬇️  Download chat",
                data="\n\n".join(
                    f"{item['role'].upper()}: {item['content']}"
                    for item in st.session_state.chat_history
                ),
                file_name="video_chat.txt",
                mime="text/plain",
            )



