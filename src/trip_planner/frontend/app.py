import streamlit as st
import uuid

from trip_planner.chatbot.chat_service import ChatBot
from trip_planner.utils.logger import Logger

logger = Logger(name= "frontend",log_file="app.log",level='debug')


## creating chatbot object
@st.cache_resource
def get_chatbot():
    return ChatBot()
chatbot = get_chatbot()


st.header("Trip Planner")

# Intializing the thread_id if not created
if "thread_id" not in st.session_state:
    thread_id = st.query_params.get("thread_id")
    if not thread_id:
        thread_id = str(uuid.uuid4())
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

###### Side bar #######
st.sidebar.title("Chats")

st.header("Recent")

# New chat functionality
if st.sidebar.button("New chat"):

    thread_id = str(uuid.uuid4())

    st.session_state.thread_id = thread_id
    st.session_state.message_history = []

    st.query_params["thread_id"] = thread_id

    st.rerun()

    

# Loading the message in the screen 
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])

user_input = st.chat_input("Type here..")

if user_input:
    st.session_state['message_history'].append({'role': 'user','content': user_input})
    with st.chat_message("user"):
        st.text(user_input)

    with st.chat_message('assistant'):
        ai_message = st.write_stream(message_chunk.content for message_chunk, metadata in chatbot.stream(
            user_input=user_input, thread_id=st.session_state.thread_id) if isinstance(message_chunk.content, str))

    st.session_state['message_history'].append({'role': 'assistant', 'content':ai_message})