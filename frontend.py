
import json
import requests
import streamlit as st
from datetime import datetime

# =========================================
# CONFIG
# =========================================

API_BASE_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="ResearchAI",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================
# CUSTOM CSS - LIGHT SAAS THEME
# =========================================

st.markdown("""
<style>
    /* Global */
    .stApp {
        background: #F8FAFC;
        color: #172033;
    }

    [data-testid="stHeader"] {
        background: rgba(248,250,252,0.95);
    }

    .block-container {
        max-width: 1250px;
        padding: 2rem 2.5rem 3rem 2.5rem;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: #FFFFFF;
        border-right: 1px solid #E8EDF4;
    }

    [data-testid="stSidebar"] .block-container {
        padding: 1.5rem 1rem;
    }

    /* Typography */
    h1, h2, h3 {
        color: #172033 !important;
        letter-spacing: -0.5px;
    }

    p, label, span {
        color: #475569;
    }

    /* Brand */
    .brand {
        font-size: 25px;
        font-weight: 800;
        color: #312E81;
        letter-spacing: -1px;
        margin-bottom: 4px;
    }

    .brand-subtitle {
        font-size: 12px;
        color: #94A3B8;
        margin-bottom: 25px;
    }

    /* Hero */
    .hero {
        background: #FFFFFF;
        border: 1px solid #E5EAF2;
        border-radius: 18px;
        padding: 30px 32px;
        margin-bottom: 28px;
        box-shadow: 0 2px 8px rgba(15,23,42,0.025);
    }

    .hero-label {
        color: #4F46E5;
        font-size: 12px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 1.2px;
    }

    .hero-title {
        color: #172033;
        font-size: 32px;
        font-weight: 750;
        letter-spacing: -1.2px;
        margin-top: 10px;
        margin-bottom: 8px;
    }

    .hero-description {
        color: #64748B;
        font-size: 15px;
        line-height: 1.6;
        margin: 0;
    }

    /* Section headings */
    .section-heading {
        color: #172033;
        font-size: 21px;
        font-weight: 750;
        letter-spacing: -0.5px;
        margin: 24px 0 14px 0;
    }

    .section-description {
        color: #94A3B8;
        font-size: 13px;
        margin-top: -8px;
        margin-bottom: 18px;
    }

    /* Cards */
    [data-testid="stVerticalBlockBorderWrapper"] {
        background: #FFFFFF;
        border: 1px solid #E7ECF3;
        border-radius: 14px;
    }

    /* Inputs */
    [data-testid="stTextArea"] textarea {
        background: #FFFFFF !important;
        color: #172033 !important;
        border: 1px solid #DCE3ED !important;
        border-radius: 10px !important;
        font-size: 14px !important;
    }

    [data-testid="stTextArea"] textarea:focus {
        border-color: #6366F1 !important;
        box-shadow: 0 0 0 2px rgba(99,102,241,0.12) !important;
    }

    /* Buttons */
    .stButton > button {
        border-radius: 9px;
        min-height: 40px;
        font-weight: 600;
        border: 1px solid #E2E8F0;
        background: #FFFFFF;
        color: #334155;
        transition: all 0.15s ease;
    }

    .stButton > button:hover {
        border-color: #818CF8;
        color: #4338CA;
        background: #F5F3FF;
    }

    .stButton > button[kind="primary"] {
        background: #4F46E5;
        border: 1px solid #4F46E5;
        color: #FFFFFF;
    }

    .stButton > button[kind="primary"]:hover {
        background: #4338CA;
        border-color: #4338CA;
        color: #FFFFFF;
    }

    /* Source cards */
    .source-card {
        background: #FFFFFF;
        border: 1px solid #E5EAF2;
        border-radius: 12px;
        padding: 16px;
        margin: 10px 0;
    }

    .source-number {
        color: #6366F1;
        font-size: 11px;
        font-weight: 700;
        text-transform: uppercase;
    }

    .source-title {
        color: #1E293B;
        font-size: 14px;
        font-weight: 650;
        margin-top: 6px;
    }

    .source-link {
        color: #4F46E5;
        font-size: 12px;
        text-decoration: none;
    }

    /* History metadata */
    .history-meta {
        color: #94A3B8;
        font-size: 12px;
    }

    /* Divider */
    hr {
        border-color: #E8EDF4;
    }

    /* Expander */
    [data-testid="stExpander"] {
        border: 1px solid #E5EAF2;
        border-radius: 10px;
        background: #FFFFFF;
    }

    /* Footer */
    .footer {
        text-align: center;
        color: #94A3B8;
        font-size: 12px;
        padding-top: 20px;
    }

    #MainMenu, footer {
        visibility: hidden;
    }
</style>
""", unsafe_allow_html=True)


# =========================================
# API FUNCTIONS
# =========================================

def api_request(method, endpoint, **kwargs):
    response = requests.request(
        method,
        f"{API_BASE_URL}{endpoint}",
        timeout=180,
        **kwargs
    )

    response.raise_for_status()

    if response.content:
        return response.json()

    return None



def run_research(query: str):
    """
    Calls the FastAPI SSE endpoint and yields events as they arrive.

    Expected backend events:
      token   -> JSON string containing the next text chunk
      sources -> JSON list of source objects
      done    -> JSON object containing research_id
      error   -> JSON object containing an error message
    """
    url = f"{API_BASE_URL}/api/v1/research/stream"

    try:
        with requests.post(
            url,
            json={"query": query},
            stream=True,
            timeout=(10, 300)
        ) as response:
            response.encoding = "utf-8"

            if not response.ok:
                try:
                    error_data = response.json()
                    message = error_data.get("detail") or error_data.get("message")
                except (ValueError, requests.exceptions.JSONDecodeError):
                    message = response.text.strip()

                raise RuntimeError(
                    message or f"Research request failed (HTTP {response.status_code})"
                )

            current_event = None

            for line in response.iter_lines(decode_unicode=True):
                if not line:
                    continue

                # Be defensive in case the HTTP library returns bytes.
                if isinstance(line, bytes):
                    line = line.decode("utf-8", errors="replace")

                if line.startswith("event:"):
                    current_event = line[len("event:"):].strip()
                    continue

                if not line.startswith("data:"):
                    continue

                data = line[len("data:"):].strip()

                try:
                    payload = json.loads(data)
                except json.JSONDecodeError as exc:
                    raise RuntimeError(
                        f"Backend sent invalid streaming data: {data[:200]}"
                    ) from exc

                if current_event == "token":
                    token = payload if isinstance(payload, str) else str(payload)
                    yield {
                        "event": "token",
                        "data": token
                    }

                elif current_event == "sources":
                    yield {
                        "event": "sources",
                        "data": payload if isinstance(payload, list) else []
                    }

                elif current_event == "done":
                    yield {
                        "event": "done",
                        "data": payload if isinstance(payload, dict) else {}
                    }

                elif current_event == "error":
                    message = (
                        payload.get("message", "Research failed")
                        if isinstance(payload, dict)
                        else str(payload)
                    )
                    raise RuntimeError(message)

                # Each SSE data line belongs to one event.
                current_event = None

    except requests.exceptions.Timeout as exc:
        raise RuntimeError("The research request timed out. Please try again.") from exc
    except requests.exceptions.ConnectionError as exc:
        raise RuntimeError(
            "Cannot connect to the backend. Please make sure FastAPI is running."
        ) from exc
    except requests.exceptions.RequestException as exc:
        raise RuntimeError(f"Backend request failed: {exc}") from exc

def get_history():
    return api_request(
        "GET",
        "/api/v1/research/history",
        params={"limit": 50, "offset": 0}
    )


def get_research_detail(research_id):
    return api_request(
        "GET",
        f"/api/v1/research/detail/{research_id}"
    )


def delete_research(research_id):
    return api_request(
        "DELETE",
        f"/api/v1/research/{research_id}"
    )


# =========================================
# ERROR HANDLING
# =========================================

def show_api_error(error):
    if isinstance(error, requests.exceptions.HTTPError):
        response = error.response

        if response is not None:
            try:
                detail = response.json().get("detail", response.text)
            except ValueError:
                detail = response.text

            st.error(f"API Error ({response.status_code}): {detail}")
        else:
            st.error("The API request failed.")

    elif isinstance(error, requests.exceptions.ConnectionError):
        st.error("Cannot connect to backend. Please start FastAPI.")

    elif isinstance(error, requests.exceptions.Timeout):
        st.error("Request timed out. Please try again.")

    else:
        st.error(f"Something went wrong: {error}")


# =========================================
# SESSION STATE
# =========================================

defaults = {
    "page": "New Research",
    "current_result": None,
    "selected_id": None,
    "confirm_delete_id": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =========================================
# HELPER FUNCTIONS
# =========================================

def format_date(value):
    if not value:
        return "Date unavailable"

    try:
        date = datetime.fromisoformat(
            value.replace("Z", "+00:00")
        )
        return date.strftime("%d %b %Y · %I:%M %p")
    except (ValueError, TypeError):
        return str(value)


def display_sources(sources):
    st.markdown('<div class="section-heading">Sources</div>',
                unsafe_allow_html=True)

    if not sources:
        st.info("No sources available for this research.")
        return

    for index, source in enumerate(sources, start=1):
        title = source.get("title") or f"Source {index}"
        url = source.get("url")
        content = source.get("content")

        st.markdown(
            f"""
            <div class="source-card">
                <div class="source-number">SOURCE {index}</div>
                <div class="source-title">{title}</div>
                {"<a class='source-link' href='" + url + "' target='_blank'>Open original article ↗</a>" if url else ""}
            </div>
            """,
            unsafe_allow_html=True
        )

        if content:
            with st.expander("Read source content"):
                st.write(content)


def display_result(result):
    st.markdown(
        '<div class="section-heading">Research Answer</div>',
        unsafe_allow_html=True
    )

    with st.container(border=True):
        st.markdown(result.get("answer", "No answer available."))

    display_sources(result.get("sources", []))


# =========================================
# SIDEBAR
# =========================================

with st.sidebar:

    st.markdown(
        """
        <div class="brand">ResearchAI.</div>
        <div class="brand-subtitle">Your intelligent research workspace</div>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    if st.button("＋  New Research", use_container_width=True):
        st.session_state.page = "New Research"
        st.session_state.current_result = None
        st.session_state.selected_id = None
        st.session_state.confirm_delete_id = None
        st.rerun()

    if st.button("▤  Research Library", use_container_width=True):
        st.session_state.page = "History"
        st.session_state.current_result = None
        st.session_state.selected_id = None
        st.session_state.confirm_delete_id = None
        st.rerun()

    st.divider()

    st.markdown("**PLATFORM**")
    st.caption("✦ AI-powered research")
    st.caption("✦ Web source discovery")
    st.caption("✦ Research history")

    st.divider()

    st.caption("Powered by")
    st.markdown("FastAPI · LangChain · Tavily")
    st.caption("ResearchAI v1.0")


# =========================================
# MAIN HEADER
# =========================================

st.markdown(
    """
    <div class="hero">
        <div class="hero-label">AI RESEARCH WORKSPACE</div>
        <div class="hero-title">Knowledge starts with a question.</div>
        <p class="hero-description">
            Explore any topic, discover reliable web sources,
            and keep your research organized in one place.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)


# =========================================
# NEW RESEARCH PAGE
# =========================================

if st.session_state.page == "New Research":

    st.markdown(
        '<div class="section-heading">Start a new research</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">Enter a topic and let AI do the research for you.</div>',
        unsafe_allow_html=True
    )

    with st.form("research_form"):

        query = st.text_area(
            "Research topic",
            placeholder="Example: How are AI agents transforming software development?",
            height=120
        )

        submitted = st.form_submit_button(
            "Generate Research  →",
            type="primary",
            use_container_width=True
        )

    if submitted:
        if not query.strip():
            st.warning("Please enter a research topic.")
        else:
            st.session_state.current_result = None
            st.session_state.selected_id = None

            st.markdown(
                '<div class="section-heading">Research Answer</div>',
                unsafe_allow_html=True
            )
            answer_placeholder = st.empty()
            status_placeholder = st.empty()

            streamed_answer = ""
            streamed_sources = []
            research_id = None

            try:
                status_placeholder.info(
                    "ResearchAI is searching the web and generating your answer..."
                )

                for event in run_research(query.strip()):
                    if event["event"] == "token":
                        streamed_answer += event["data"]
                        answer_placeholder.markdown(streamed_answer + "▌")

                    elif event["event"] == "sources":
                        streamed_sources = event["data"]

                    elif event["event"] == "done":
                        research_id = event["data"].get("research_id")

                if not streamed_answer.strip():
                    raise RuntimeError(
                        "The backend completed the request but returned an empty answer."
                    )

                answer_placeholder.markdown(streamed_answer)
                status_placeholder.success("Your research is ready.")

                st.session_state.current_result = {
                    "answer": streamed_answer,
                    "sources": streamed_sources,
                    "research_id": research_id
                }

                if research_id is not None:
                    st.caption(f"Saved to your research library · ID: {research_id}")

                display_sources(streamed_sources)

            except Exception as error:
                status_placeholder.empty()
                answer_placeholder.empty()
                show_api_error(error)


# =========================================
# HISTORY PAGE
# =========================================

elif st.session_state.page == "History":

    st.markdown(
        '<div class="section-heading">Your research library</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">Browse, open and manage your previous research.</div>',
        unsafe_allow_html=True
    )

    try:
        history = get_history()

        if not history:
            st.info("Your library is empty. Start your first research.")

        else:
            st.caption(f"{len(history)} research records")

            for item in history:

                research_id = item.get("id")
                research_query = item.get("query", "Untitled research")
                created_at = format_date(item.get("created_at"))

                with st.container(border=True):

                    left, right = st.columns([5, 2])

                    with left:
                        st.markdown(f"**{research_query}**")
                        st.markdown(
                            f'<div class="history-meta">Research ID: {research_id} &nbsp; · &nbsp; {created_at}</div>',
                            unsafe_allow_html=True
                        )

                    with right:

                        is_open = (
                            st.session_state.selected_id == research_id
                        )

                        if st.button(
                            "Close" if is_open else "Open",
                            key=f"open_{research_id}",
                            use_container_width=True
                        ):

                            if is_open:
                                st.session_state.selected_id = None
                                st.session_state.current_result = None

                            else:
                                try:
                                    with st.spinner("Loading research..."):
                                        detail = get_research_detail(research_id)

                                    st.session_state.current_result = {
                                        "answer": detail.get("answer", ""),
                                        "sources": detail.get("sources", [])
                                    }

                                    st.session_state.selected_id = research_id

                                except requests.exceptions.RequestException as error:
                                    show_api_error(error)

                            st.rerun()

                        if st.button(
                            "Delete",
                            key=f"delete_{research_id}",
                            use_container_width=True
                        ):
                            st.session_state.confirm_delete_id = research_id
                            st.rerun()

                    # DELETE CONFIRMATION

                    if st.session_state.confirm_delete_id == research_id:

                        st.warning(
                            "Are you sure? This research will be permanently deleted."
                        )

                        confirm_col, cancel_col = st.columns(2)

                        with confirm_col:

                            if st.button(
                                "Confirm Delete",
                                key=f"confirm_{research_id}",
                                type="primary",
                                use_container_width=True
                            ):
                                try:
                                    delete_research(research_id)

                                    if st.session_state.selected_id == research_id:
                                        st.session_state.selected_id = None
                                        st.session_state.current_result = None

                                    st.session_state.confirm_delete_id = None

                                    st.success("Research deleted successfully.")
                                    st.rerun()

                                except requests.exceptions.RequestException as error:
                                    show_api_error(error)

                        with cancel_col:

                            if st.button(
                                "Cancel",
                                key=f"cancel_{research_id}",
                                use_container_width=True
                            ):
                                st.session_state.confirm_delete_id = None
                                st.rerun()

                    # RESEARCH DETAIL

                    if st.session_state.selected_id == research_id:

                        st.divider()

                        if st.session_state.current_result:
                            display_result(
                                st.session_state.current_result
                            )

    except requests.exceptions.RequestException as error:
        show_api_error(error)


# =========================================
# FOOTER
# =========================================

st.divider()

st.markdown(
    """
    <div class="footer">
        ResearchAI · Built with FastAPI, LangChain, Tavily & Streamlit
    </div>
    """,
    unsafe_allow_html=True
)
