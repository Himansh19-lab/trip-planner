
import streamlit as st
import uuid

from trip_planner.chatbot.chat_service import ChatBot
from trip_planner.utils.logger import Logger


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Trip Planner",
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
# 2. CHATBOT INITIALIZATION
# ============================================================

@st.cache_resource
def get_chatbot():
    return ChatBot()


chatbot = get_chatbot()


# ============================================================
# 3. SESSION STATE INITIALIZATION
# ============================================================

def initialize_session():

    if "thread_id" not in st.session_state:

        url_thread_id = st.query_params.get("thread_id")

        st.session_state.thread_id = (
            url_thread_id if url_thread_id else str(uuid.uuid4())
        )

    if "message_history" not in st.session_state:

        st.session_state.message_history = (
            chatbot.get_history(st.session_state.thread_id) or []
        )

    if "chat_threads" not in st.session_state:

        st.session_state.chat_threads = list(
            dict.fromkeys(chatbot.get_all_threads())
        )

    if "pending_prompt" not in st.session_state:
        st.session_state.pending_prompt = None


initialize_session()


# ============================================================
# 4. UTILITY FUNCTIONS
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


def get_role_and_content(message):

    if isinstance(message, dict):

        return (
            message.get("role"),
            get_message_content(message)
        )

    message_type = getattr(message, "type", "")

    if message_type == "human":
        role = "user"

    elif message_type in ("ai", "assistant"):
        role = "assistant"

    else:
        role = None

    return role, get_message_content(message)


def get_chat_title(thread_id):

    try:

        messages = chatbot.get_history(thread_id) or []

        for message in messages:

            role, content = get_role_and_content(message)

            if role == "user":

                content = content.strip()

                if content:

                    return content[:30] + (
                        "..." if len(content) > 30 else ""
                    )

        return "New Chat"

    except Exception as error:

        logger.error(f"Unable to get conversation title: {error}")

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

    st.session_state.message_history = (
        chatbot.get_history(thread_id) or []
    )

    st.query_params["thread_id"] = thread_id


def render_history():

    for message in st.session_state.message_history:

        role, content = get_role_and_content(message)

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
# 5. CUSTOM CSS
# ============================================================

st.markdown(
    """
    <style>

    /* =========================================
       MAIN APPLICATION
    ========================================= */

    .stApp {
        background-color: #FFFFFF;
        color: #202123;
    }

    .block-container {
        max-width: 850px;
        padding-top: 1rem;
        padding-bottom: 7rem;
    }

    header[data-testid="stHeader"] {
        background-color: #FFFFFF;
    }

    footer {
        visibility: hidden;
    }


    /* =========================================
       SIDEBAR
    ========================================= */

    section[data-testid="stSidebar"] {
        background-color: #F7F7F8;
        border-right: 1px solid #E5E5E5;
    }

    section[data-testid="stSidebar"] .block-container {
        padding: 1.2rem 0.9rem;
    }

    /* New Chat and Recent Conversation buttons */

    section[data-testid="stSidebar"] button {
        background-color: #2563EB !important;
        color: #FFFFFF !important;
        border: 1px solid #2563EB !important;
        border-radius: 9px !important;
        font-weight: 500 !important;
        transition: background-color 0.2s ease;
    }

    section[data-testid="stSidebar"] button:hover {
        background-color: #1D4ED8 !important;
        border-color: #1D4ED8 !important;
    }

    section[data-testid="stSidebar"] button p {
        color: #FFFFFF !important;
    }


    /* =========================================
       HEADER
    ========================================= */

    .main-header {
        font-size: 18px;
        font-weight: 600;
        color: #202123;
    }


    /* =========================================
       CHAT MESSAGE CONTAINER
    ========================================= */

    [data-testid="stChatMessage"] {
        background: transparent !important;
        border: none !important;
        padding: 12px 0 !important;
        width: 100% !important;
    }


    /* =========================================
       USER MESSAGE - RIGHT SIDE
    ========================================= */

    [data-testid="stChatMessage"]:has(
        [data-testid="chatAvatarIcon-user"]
    ) {
        flex-direction: row-reverse !important;
    }

    [data-testid="stChatMessage"]:has(
        [data-testid="chatAvatarIcon-user"]
    ) [data-testid="stChatMessageContent"] {

        background-color: #F1F1F1 !important;
        color: #202123 !important;

        border-radius: 20px !important;

        padding: 12px 18px !important;

        max-width: 75% !important;

        margin-left: auto !important;
        margin-right: 0 !important;
    }


    /* =========================================
       AI MESSAGE - LEFT SIDE
    ========================================= */

    [data-testid="stChatMessage"]:has(
        [data-testid="chatAvatarIcon-assistant"]
    ) {
        flex-direction: row !important;
    }

    [data-testid="stChatMessage"]:has(
        [data-testid="chatAvatarIcon-assistant"]
    ) [data-testid="stChatMessageContent"] {

        background: transparent !important;
        color: #202123 !important;

        border: none !important;
        border-radius: 0 !important;

        padding: 8px 4px !important;

        max-width: 100% !important;

        margin-left: 0 !important;
        margin-right: auto !important;
    }


    /* Message typography */

    [data-testid="stChatMessageContent"] p {
        color: inherit !important;
        line-height: 1.7 !important;
    }


    /* =========================================
       CHAT INPUT
    ========================================= */

    [data-testid="stChatInput"] {
        background-color: #FFFFFF !important;

        border: 1px solid #D9D9E3 !important;

        border-radius: 24px !important;

        box-shadow: 0 3px 12px rgba(0, 0, 0, 0.06);

        padding: 5px 10px !important;
    }

    [data-testid="stChatInput"] textarea {
        background-color: transparent !important;
        color: #202123 !important;

        border: none !important;
        box-shadow: none !important;
    }

    [data-testid="stChatInput"] textarea:focus {
        border: none !important;
        box-shadow: none !important;
    }


    /* =========================================
       WELCOME SCREEN
    ========================================= */

    .welcome-spacer {
        height: 18vh;
    }


    /* =========================================
       GENERAL BUTTONS
    ========================================= */

    .stButton button {
        border-radius: 10px;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# 6. SIDEBAR
# ============================================================

with st.sidebar:

    # Branding

    st.markdown("### 🧭 Trip Planner")
    st.caption("Your AI Travel Assistant")

    st.markdown("")

    # New Chat

    if st.button(
        "＋  New Chat",
        type="primary",
        use_container_width=True,
        key="new_chat_button"
    ):

        reset_chat()
        st.rerun()

    st.divider()

    st.caption("RECENT CONVERSATIONS")

    # Conversation history

    for thread_id in reversed(st.session_state.chat_threads):

        title = get_chat_title(thread_id)

        if title == "New Chat":
            continue

        if st.button(
            f"💬  {title}",
            key=f"thread_{thread_id}",
            type="secondary",
            use_container_width=True
        ):

            load_conversation(thread_id)
            st.rerun()

    st.divider()

    st.caption("Powered by AI")


# ============================================================
# 7. MAIN HEADER
# ============================================================

header_col1, header_col2 = st.columns([5, 1])

with header_col1:

    st.markdown(
        '<div class="main-header">Trip Planner</div>',
        unsafe_allow_html=True
    )

with header_col2:

    st.caption("● Online")

st.divider()


# ============================================================
# 8. WELCOME SCREEN
# ============================================================

if not st.session_state.message_history:

    st.markdown(
        '<div class="welcome-spacer"></div>',
        unsafe_allow_html=True
    )

    st.markdown(
        "## Where would you like to go?",
        text_alignment="center"
    )

    st.caption(
        "Plan your next journey with your AI travel assistant.",
        text_alignment="center"
    )

    st.markdown("")
    st.markdown("")

    col1, col2 = st.columns(2)

    with col1:

        if st.button(
            "🏔️  Plan an adventure trip",
            use_container_width=True
        ):

            st.session_state.pending_prompt = (
                "Suggest an exciting adventure trip for me."
            )

            st.rerun()

        if st.button(
            "💰  Plan a budget trip",
            use_container_width=True
        ):

            st.session_state.pending_prompt = (
                "Help me plan an affordable trip."
            )

            st.rerun()

    with col2:

        if st.button(
            "🏖️  Explore beach destinations",
            use_container_width=True
        ):

            st.session_state.pending_prompt = (
                "Suggest some beautiful beach destinations."
            )

            st.rerun()

        if st.button(
            "🗺️  Create an itinerary",
            use_container_width=True
        ):

            st.session_state.pending_prompt = (
                "Help me create a detailed travel itinerary."
            )

            st.rerun()


# ============================================================
# 9. DISPLAY CONVERSATION HISTORY
# ============================================================

render_history()


# ============================================================
# 10. CHAT INPUT AND STREAMING
# ============================================================

user_input = st.chat_input(
    "Message Trip Planner..."
)

# Handle welcome-screen suggestions

if st.session_state.pending_prompt:

    user_input = st.session_state.pending_prompt
    st.session_state.pending_prompt = None


if user_input:

    logger.info(f"User input: {user_input}")

    # Register conversation thread

    add_thread(st.session_state.thread_id)

    # Display user query on right

    with st.chat_message("user", avatar="👤"):
        st.markdown(user_input)

    st.session_state.message_history.append({
        "role": "user",
        "content": user_input
    })

    # Display AI answer on left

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

            logger.exception(f"Chatbot error: {error}")

            response_placeholder.error(
                "Something went wrong. Please try again."
            )

    st.rerun()
