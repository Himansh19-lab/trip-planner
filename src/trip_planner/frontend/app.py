
import streamlit as st
import uuid

from trip_planner.chatbot.chat_service import ChatBot
from trip_planner.utils.logger import Logger


logger = Logger(name= "frontend",log_file="app.log",level='debug')

st.header("Trip Planner")

# ----------------------------------------------
#               UTITLIES
# ----------------------------------------------

def generate_thread_id():
    thread_id = str(uuid.uuid4())
    return thread_id

def reset_chat():
    thread_id = generate_thread_id()
    st.session_state.thread_id = thread_id
    st.session_state.message_history = []
    st.query_params["thread_id"] = thread_id

def load_conversation(thread_id):

    st.session_state['thread_id'] = thread_id
    st.query_params['thread_id'] = thread_id

    messages = chatbot.get_history(thread_id=st.session_state.thread_id)
    st.session_state.message_history = [
    {
        "role": "user" if message.type == "human" else "assistant",
        "content": message.content
    }
    for message in messages
    if message.type in ("human", "ai")
]

def get_title(first_message):
    
    raw_content = str(first_message.content).strip()

    if not raw_content:
        return "New Chat"

    return raw_content[:20] + ("..." if len(raw_content) > 20 else "")

def initialize_session():
    if "thread_id" not in st.session_state:

        thread_id = st.query_params.get("thread_id")

        if not thread_id:
            thread_id = generate_thread_id()
            st.query_params['thread_id'] = thread_id

        st.session_state.thread_id = thread_id


    if "message_history" not in st.session_state:

        messages = chatbot.get_history(thread_id=st.session_state.thread_id)
        st.session_state.message_history = [
        {
            "role": "user" if message.type == "human" else "assistant",
            "content": message.content
        }
        for message in messages
        if message.type in ("human", "ai")
    ]
# ----------------------------------------------
#       Creating chatbot object
# ----------------------------------------------

@st.cache_resource
def get_chatbot():
    return ChatBot()
chatbot = get_chatbot()

# ----------------------------------------------
#               SESSION SETUP
# ----------------------------------------------

initialize_session()

st.session_state.chat_threads  = chatbot.get_all_threads()

# Remove duplicates
st.session_state.chat_threads = list(
    dict.fromkeys(st.session_state.chat_threads)
)


# ----------------------------------------------
#               SIDE BAR UI 
# ----------------------------------------------

st.sidebar.title("Chats")

# New chat functionality
if st.sidebar.button("New chat", icon=":material/edit_square:"):
    reset_chat()
    logger.info("Creating new thread")

    
st.sidebar.header("Recent")

for thread_id in reversed(st.session_state['chat_threads']):
    
    messages = chatbot.get_history(thread_id)

    first_message = next((msg for msg in messages if msg.type == "human"),None)
    if first_message:
        title = get_title(first_message)
        if st.sidebar.button(title,key=f"chat_{thread_id}",icon=":material/chat:"):
            load_conversation(thread_id)
            st.rerun()


# ----------------------------------------------
#               CHAT HISTORY
# ----------------------------------------------

# Loading the message in the current screen 
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])


# ----------------------------------------------
#               STYLING
# ----------------------------------------------

st.markdown(
    """
    <style>
    /* 1. Oval / Pill Chat Input Box */
    div[data-testid="stChatInput"] {
        border-radius: 999px !important;
        padding: 4px 14px !important;
        border: 1px solid #D1D5DB !important;
        background-color: #F9FAFB !important;
    }
    div[data-testid="stChatInput"] > div,
    div[data-testid="stChatInput"] textarea {
        border-radius: 999px !important;
        background-color: transparent !important;
    }

    /* 2. Base Oval / Pill Bubble for ALL Chat Messages */
    div[data-testid="stChatMessage"] {
        border-radius: 28px !important;
        padding: 10px 20px !important;
        width: fit-content !important;
        max-width: 75% !important;
        margin-bottom: 12px !important;
        align-items: center !important;
    }

    /* 3. AI / Assistant Messages -> Left Aligned */
    div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) {
        margin-right: auto !important;
        margin-left: 0 !important;
        background-color: #F3F4F6 !important;
        color: #111827 !important;
    }

    /* 4. User Messages -> Right Aligned */
    div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
        margin-left: auto !important;
        margin-right: 0 !important;
        flex-direction: row-reverse !important;
        background-color: #E0E7FF !important;
        color: #111827 !important;
    }

    /* Fix text spacing when user avatar is flipped to the right */
    div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) div[data-testid="stChatMessageContent"] {
        text-align: right !important;
        margin-right: 10px !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ----------------------------------------------
#               USER INPUT
# ----------------------------------------------

user_input = st.chat_input("Type here..")

if user_input:
    
    st.session_state['message_history'].append({'role': 'user','content': user_input})
    with st.chat_message("user"):
        st.text(user_input)

    with st.chat_message('assistant'):
        ai_message = st.write_stream(message_chunk.content for message_chunk, metadata in chatbot.stream(
            user_input=user_input, thread_id=st.session_state.thread_id) if isinstance(message_chunk.content, str))

    st.session_state['message_history'].append({'role': 'assistant', 'content':ai_message})

    st.session_state.chat_threads = chatbot.get_all_threads()
    st.rerun()

