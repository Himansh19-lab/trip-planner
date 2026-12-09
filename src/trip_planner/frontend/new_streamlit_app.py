
import streamlit as st
import uuid

from trip_planner.chatbot.chat_service import ChatBot
from trip_planner.utils.logger import Logger


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Trip Planner | AI Travel Assistant",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded"
)

logger = Logger(
    name="frontend",
    log_file="app.log",
    level="debug"
)


# ============================================================
# CHATBOT INITIALIZATION
# ============================================================

@st.cache_resource
def get_chatbot():
    return ChatBot()


chatbot = get_chatbot()


# ============================================================
# SESSION STATE
# ============================================================

def initialize_session():

    if "thread_id" not in st.session_state:

        url_thread_id = st.query_params.get("thread_id")

        st.session_state.thread_id = (
            url_thread_id if url_thread_id else str(uuid.uuid4())
        )

    if "message_history" not in st.session_state:

        st.session_state.message_history = chatbot.get_history(
            st.session_state.thread_id
        )

    if "chat_threads" not in st.session_state:

        st.session_state.chat_threads = list(
            dict.fromkeys(chatbot.get_all_threads())
        )

    if "pending_prompt" not in st.session_state:
        st.session_state.pending_prompt = None


initialize_session()


# ============================================================
# UTILITY FUNCTIONS
# ============================================================

def generate_thread_id():
    return str(uuid.uuid4())


def get_message_content(message):

    if isinstance(message, dict):
        content = message.get("content", "")
    else:
        content = getattr(message, "content", message)

    if isinstance(content, str):
        return content

    if isinstance(content, list):

        parts = []

        for item in content:

            if isinstance(item, dict):
                if item.get("type") == "text":
                    parts.append(item.get("text", ""))
            else:
                parts.append(str(item))

        return "".join(parts)

    return str(content)


def get_chat_title(thread_id):

    try:

        messages = chatbot.get_history(thread_id)

        for message in messages:

            if isinstance(message, dict):

                role = message.get("role")

                if role == "user":
                    content = get_message_content(message)
                    return content[:25] + (
                        "..." if len(content) > 25 else ""
                    )

            elif getattr(message, "type", "") == "human":

                content = get_message_content(message).strip()

                if content:
                    return content[:25] + (
                        "..." if len(content) > 25 else ""
                    )

        return "New Chat"

    except Exception as error:

        logger.error(f"Unable to get chat title: {error}")
        return "New Chat"


def add_thread(thread_id):

    if thread_id not in st.session_state.chat_threads:

        chatbot.store_thread(thread_id)

        st.session_state.chat_threads = list(
            dict.fromkeys(chatbot.get_all_threads())
        )


def reset_chat():

    thread_id = generate_thread_id()

    st.session_state.thread_id = thread_id
    st.session_state.message_history = []

    st.query_params["thread_id"] = thread_id


def load_conversation(thread_id):

    st.session_state.thread_id = thread_id

    st.session_state.message_history = chatbot.get_history(
        thread_id
    )

    st.query_params["thread_id"] = thread_id


def render_history():

    for message in st.session_state.message_history:

        if isinstance(message, dict):

            role = message.get("role")
            content = get_message_content(message)

        else:

            message_type = getattr(message, "type", "")

            if message_type == "human":
                role = "user"

            elif message_type in ("ai", "assistant"):
                role = "assistant"

            else:
                continue

            content = get_message_content(message)

        if role not in ("user", "assistant"):
            continue

        with st.chat_message(
            role,
            avatar="👤" if role == "user" else "🧭"
        ):
            st.markdown(content)


def extract_stream_content(chunk):

    if isinstance(chunk, tuple):
        chunk = chunk[0]

    content = getattr(chunk, "content", "")

    if isinstance(content, str):
        return content

    if isinstance(content, list):

        parts = []

        for item in content:

            if isinstance(item, dict) and item.get("type") == "text":
                parts.append(item.get("text", ""))

        return "".join(parts)

    return ""


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown(
    """
    <style>

    /* Main application */

    .stApp {
        background-color: #F8FAFC;
        color: #0F172A;
    }

    .block-container {
        max-width: 1100px;
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    /* Sidebar */

    section[data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid #E2E8F0;
    }

    section[data-testid="stSidebar"] .block-container {
        padding-top: 1.5rem;
    }

    /* Sidebar buttons */

    section[data-testid="stSidebar"] button {
        background-color: #2563EB !important;
        color: #FFFFFF !important;
        border: 1px solid #2563EB !important;
        border-radius: 9px !important;
        font-weight: 600 !important;
    }

    section[data-testid="stSidebar"] button:hover {
        background-color: #1D4ED8 !important;
        border-color: #1D4ED8 !important;
        color: #FFFFFF !important;
    }

    section[data-testid="stSidebar"] button p {
        color: #FFFFFF !important;
    }

    /* Main header */

    .app-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 12px 0 22px 0;
        border-bottom: 1px solid #E2E8F0;
        margin-bottom: 25px;
    }

    .app-title {
        font-size: 23px;
        font-weight: 700;
        color: #0F172A;
    }

    .app-subtitle {
        font-size: 13px;
        color: #64748B;
        margin-top: 3px;
    }

    .status-pill {
        background: #DCFCE7;
        color: #15803D;
        padding: 6px 12px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
    }

    /* Welcome screen */

    .welcome-container {
        text-align: center;
        padding: 55px 15px 30px 15px;
    }

    .welcome-icon {
        font-size: 45px;
        margin-bottom: 15px;
    }

    .welcome-title {
        font-size: 32px;
        font-weight: 750;
        color: #0F172A;
        margin-bottom: 10px;
    }

    .welcome-description {
        color: #64748B;
        font-size: 15px;
    }

    /* Chat messages */

    .stChatMessage {
        background: transparent !important;
        border: none !important;
        padding: 10px 0 !important;
    }

    /* User message - right aligned */

    .stChatMessage:has(
        [data-testid="chatAvatarIcon-user"]
    ) {
        flex-direction: row-reverse !important;
    }

    .stChatMessage:has(
        [data-testid="chatAvatarIcon-user"]
    ) [data-testid="stChatMessageContent"] {
        background-color: #2563EB !important;
        color: #FFFFFF !important;
        border-radius: 16px 16px 4px 16px !important;
        padding: 12px 16px !important;
        max-width: 75% !important;
        margin-left: auto !important;
    }

    /* AI message - left aligned */

    .stChatMessage:has(
        [data-testid="chatAvatarIcon-assistant"]
    ) {
        flex-direction: row !important;
    }

    .stChatMessage:has(
        [data-testid="chatAvatarIcon-assistant"]
    ) [data-testid="stChatMessageContent"] {
        background-color: #F1F5F9 !important;
        color: #1E293B !important;
        border-radius: 16px 16px 16px 4px !important;
        padding: 12px 16px !important;
        max-width: 80% !important;
        margin-right: auto !important;
    }

    .stChatMessage p {
        color: inherit;
    }

    /* Chat input */

    .stChatInput textarea {
        background-color: #FFFFFF !important;
        color: #0F172A !important;
        border: 1px solid #CBD5E1 !important;
        border-radius: 14px !important;
    }

    .stChatInput textarea:focus {
        border-color: #2563EB !important;
        box-shadow: 0 0 0 2px #DBEAFE !important;
    }

    /* General buttons */

    .stButton button {
        border-radius: 9px;
    }

    h1, h2, h3 {
        color: #0F172A;
    }

    footer {
        visibility: hidden;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    # Branding using native Streamlit components.
    # No HTML is used in this section.

    st.markdown("## 🧭 Trip Planner")
    st.caption("AI Travel Assistant")

    st.markdown("")

    # New Chat button

    if st.button(
        "＋  New Chat",
        type="primary",
        use_container_width=True,
        key="new_chat_button"
    ):

        reset_chat()
        st.rerun()

    st.divider()

    st.markdown("##### RECENT CONVERSATIONS")

    # Recent conversations

    for thread_id in reversed(st.session_state.chat_threads):

        title = get_chat_title(thread_id)

        if title == "New Chat":
            continue

        if st.button(
            f"💬  {title}",
            key=f"chat_{thread_id}",
            type="secondary",
            use_container_width=True
        ):

            load_conversation(thread_id)
            st.rerun()

    st.divider()

    st.caption("Powered by AI")




# ============================================================
# MAIN HEADER
# ============================================================

header_col1, header_col2 = st.columns([5, 1])

with header_col1:
    st.markdown(
        "### Trip Planning Assistant"
    )
    st.caption(
        "Your personal AI travel companion"
    )

with header_col2:
    st.markdown(
        """
        <div style="
            background-color: #DCFCE7;
            color: #15803D;
            padding: 7px 12px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: 600;
            text-align: center;
            white-space: nowrap;
            margin-top: 10px;
        ">
            ● Assistant Ready
        </div>
        """,
        unsafe_allow_html=True
    )

st.divider()

# ============================================================
# WELCOME SCREEN
# ============================================================

if not st.session_state.message_history:

    st.markdown("")
    st.markdown("")

    # Welcome heading
    st.markdown(
        "<h1 style='text-align:center; color:#0F172A;'>"
        "🌍 Where would you like to go?"
        "</h1>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<p style='text-align:center; color:#64748B;'>"
        "Tell me your travel plans. I'll help you discover "
        "destinations and create your itinerary."
        "</p>",
        unsafe_allow_html=True
    )

    st.markdown("")
    st.markdown("")

    col1, col2 = st.columns(2)

    with col1:

        if st.button(
            "🏔️  Adventure trip",
            use_container_width=True
        ):
            st.session_state.pending_prompt = (
                "Suggest an exciting adventure trip for me."
            )
            st.rerun()

        if st.button(
            "💰  Budget travel",
            use_container_width=True
        ):
            st.session_state.pending_prompt = (
                "Help me plan an affordable trip."
            )
            st.rerun()

    with col2:

        if st.button(
            "🏖️  Beach holiday",
            use_container_width=True
        ):
            st.session_state.pending_prompt = (
                "Suggest a relaxing beach holiday."
            )
            st.rerun()

        if st.button(
            "🗺️  Create itinerary",
            use_container_width=True
        ):
            st.session_state.pending_prompt = (
                "Help me create a detailed travel itinerary."
            )
            st.rerun()


# ============================================================
# DISPLAY CHAT HISTORY
# ============================================================

render_history()


# ============================================================
# CHAT INPUT AND STREAMING
# ============================================================

user_input = st.chat_input(
    "Ask anything about your next trip..."
)

if st.session_state.pending_prompt:

    user_input = st.session_state.pending_prompt
    st.session_state.pending_prompt = None


if user_input:

    logger.info(f"User input: {user_input}")

    # Register thread only when first message is sent

    add_thread(st.session_state.thread_id)

    # Display user message

    with st.chat_message("user", avatar="👤"):
        st.markdown(user_input)

    st.session_state.message_history.append({
        "role": "user",
        "content": user_input
    })

    # Generate AI response

    with st.chat_message("assistant", avatar="🧭"):

        response_placeholder = st.empty()
        full_response = ""

        try:

            response_stream = chatbot.stream(
                user_input=user_input,
                thread_id=st.session_state.thread_id
            )

            for chunk in response_stream:

                content = extract_stream_content(chunk)

                if content:

                    full_response += content

                    response_placeholder.markdown(
                        full_response + "▌"
                    )

            response_placeholder.markdown(full_response)

            st.session_state.message_history.append({
                "role": "assistant",
                "content": full_response
            })

            logger.info("AI response generated successfully")

        except Exception as error:

            logger.error(f"Chatbot error: {error}")

            response_placeholder.error(
                "Something went wrong. Please try again."
            )

    st.rerun()
