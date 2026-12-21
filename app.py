
import os
import sys
import streamlit as st
import streamlit.components.v1 as components
import requests

# =====================================
# PROJECT PATH
# =====================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE_DIR)
sys.path.insert(0, BASE_DIR)

from agents.first_agent import FirstAgent
from agents.writer_agent import WriterAgent
from agents.chat_agent import ChatAgent

from database import (
    create_table,
    save_search,
    get_history,
    get_conversation,
    update_messages,
    clear_history
)

# =====================================
# PAGE SETTINGS
# =====================================

st.set_page_config(
    page_title="Multi-Agent AI Automation",
    page_icon="🤖",
    layout="wide"
)

# =====================================
# VOICE COMPONENT
# =====================================

VOICE_DIR = os.path.join(BASE_DIR, "live_voice_component")
VOICE_HTML = os.path.join(VOICE_DIR, "index.html")

if not os.path.isfile(VOICE_HTML):
    st.error("Voice component index.html is missing.")
    st.stop()

live_voice = components.declare_component(
    "live_voice",
    path=VOICE_DIR
)

# =====================================
# LAVENDER + WHITE THEME
# =====================================

st.markdown("""
<style>
.stApp {
    background-color: #F3EDFF;
}

[data-testid="stSidebar"] {
    background-color: #FFFFFF;
}

[data-testid="stChatMessage"] {
    background-color: #FFFFFF;
    border-radius: 12px;
    padding: 12px;
}

.stTextInput input {
    background-color: #FFFFFF;
    border-radius: 12px;
}

.stButton button {
    border-radius: 10px;
}

h1, h2, h3 {
    color: #63468A;
}
</style>
""", unsafe_allow_html=True)

# =====================================
# DATABASE
# =====================================

create_table()

# =====================================
# AGENTS
# =====================================

researcher = FirstAgent("Research Agent")
writer = WriterAgent()
chat_agent = ChatAgent()

# =====================================
# SESSION STATE
# =====================================

defaults = {
    "active_conversation_id": None,
    "messages": [],
    "chat_draft": "",
    "pending_message": None,
    "voice_widget_id": 0,
    "last_voice_text": ""
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# =====================================
# NEW CHAT
# =====================================

def new_chat():
    st.session_state.active_conversation_id = None
    st.session_state.messages = []
    st.session_state.chat_draft = ""
    st.session_state.pending_message = None
    st.session_state.last_voice_text = ""
    st.session_state.voice_widget_id += 1

# =====================================
# LOAD OLD CHAT
# =====================================

def load_old_chat(conversation_id):
    try:
        conversation = get_conversation(conversation_id)

        if not conversation:
            st.error("Conversation not found.")
            return

        messages = conversation.get("messages", [])

        if not messages:
            messages = [{
                "role": "user",
                "content": conversation["topic"]
            }]

            if conversation.get("summary"):
                messages.append({
                    "role": "assistant",
                    "content": conversation["summary"]
                })

        st.session_state.active_conversation_id = conversation_id
        st.session_state.messages = messages
        st.session_state.chat_draft = ""
        st.session_state.pending_message = None
        st.session_state.last_voice_text = ""
        st.session_state.voice_widget_id += 1

    except Exception as e:
        st.error(f"History Error: {e}")

# =====================================
# SAVE CHAT
# =====================================

def save_current_chat():
    conversation_id = st.session_state.active_conversation_id

    if conversation_id is not None:
        update_messages(
            conversation_id,
            st.session_state.messages
        )

# =====================================
# AI CHAT AGENT
# =====================================

def ask_ai(messages):
    conversation_id = st.session_state.active_conversation_id

    conversation = get_conversation(conversation_id)

    if not conversation:
        raise ValueError("Conversation not found.")

    topic = conversation.get("topic", "")
    summary = conversation.get("summary", "")

    if not summary:
        for message in messages:
            if message["role"] == "assistant":
                summary = message["content"]
                break

    chat_messages = messages[2:] if len(messages) >= 2 else messages

    return chat_agent.reply(
        topic=topic,
        summary=summary,
        messages=chat_messages
    )

# =====================================
# FIRST RESPONSE USING AGENTS
# =====================================

def generate_first_response(topic):
    with st.spinner("Research Agent is working..."):
        research_result = researcher.work(topic)

    with st.spinner("Writer Agent is preparing content..."):
        final_result = writer.write(research_result)

    return str(final_result)

# =====================================
# PROCESS MESSAGE
# =====================================

def process_chat(user_message):
    user_message = user_message.strip()

    if not user_message:
        return

    is_new_chat = (
        st.session_state.active_conversation_id is None
    )

    if is_new_chat:
        conversation_id = save_search(user_message)
        st.session_state.active_conversation_id = conversation_id

    st.session_state.messages.append({
        "role": "user",
        "content": user_message
    })

    save_current_chat()

    try:
        if is_new_chat:
            try:
                answer = generate_first_response(user_message)

                if not answer.strip():
                    raise ValueError("Empty response from agents")

            except Exception as agent_error:
                st.warning(
                    f"Agents unavailable. Using AI Chat Agent instead: {agent_error}"
                )
                answer = ask_ai(st.session_state.messages)

        else:
            with st.spinner("AI Chat Agent is thinking..."):
                answer = ask_ai(st.session_state.messages)

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer
        })

        save_current_chat()

    except requests.exceptions.ConnectionError:
        st.error("Ollama is not running. Start Ollama and try again.")

    except requests.exceptions.Timeout:
        st.error("AI response timed out. Please try again.")

    except Exception as e:
        st.error(f"Chat Error: {e}")

# =====================================
# SEND MESSAGE CALLBACK
# =====================================

def queue_message():
    message = st.session_state.chat_draft.strip()

    if message:
        st.session_state.pending_message = message
        st.session_state.chat_draft = ""
        st.session_state.last_voice_text = ""
        st.session_state.voice_widget_id += 1

# =====================================
# SIDEBAR
# =====================================

with st.sidebar:

    st.title("🤖 AI Automation")

    if st.button("＋ New Chat", use_container_width=True):
        new_chat()
        st.rerun()

    st.divider()

    st.subheader("💬 Chat History")

    history = get_history()

    if history:
        for item in history:

            conversation_id = item[0]
            topic = item[1]

            active = (
                conversation_id ==
                st.session_state.active_conversation_id
            )

            label = f"● {topic}" if active else str(topic)

            if st.button(
                label,
                key=f"history_{conversation_id}",
                use_container_width=True
            ):
                load_old_chat(conversation_id)
                st.rerun()

    else:
        st.caption("No chat history yet.")

    st.divider()

    if st.button("🗑️ Clear All History", use_container_width=True):
        clear_history()
        new_chat()
        st.rerun()

# =====================================
# MAIN SCREEN
# =====================================

st.title("🤖 Multi-Agent AI Automation")

st.caption(
    "Research Agent  •  Writer Agent  •  AI Chat Agent"
)

st.divider()

# =====================================
# DISPLAY CONVERSATION
# =====================================

if st.session_state.messages:

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

else:

    st.info(
        "Hello! 👋 Ask me anything. "
        "Type your topic or use voice input."
    )

# =====================================
# CHAT INPUT + VOICE + SEND
# =====================================

input_col, voice_col, send_col = st.columns(
    [6, 1, 1],
    vertical_alignment="bottom"
)

# =====================================
# VOICE COMPONENT
# =====================================

with voice_col:

    voice_text = live_voice(
        key=f"live_voice_{st.session_state.voice_widget_id}",
        default="",
        height=75
    )

# =====================================
# UPDATE VOICE TRANSCRIPT
# =====================================

if isinstance(voice_text, str) and voice_text.strip():

    if voice_text != st.session_state.last_voice_text:

        st.session_state.last_voice_text = voice_text

        st.session_state.chat_draft = voice_text

# =====================================
# MESSAGE INPUT
# =====================================

with input_col:

    st.text_input(
        "Message",
        key="chat_draft",
        placeholder="Type or speak your message...",
        label_visibility="collapsed"
    )

# =====================================
# SEND BUTTON
# =====================================

with send_col:

    st.button(
        "➤",
        key="send_message",
        help="Send message",
        use_container_width=True,
        on_click=queue_message
    )

# =====================================
# PROCESS PENDING MESSAGE
# =====================================

if st.session_state.pending_message:

    message = st.session_state.pending_message

    st.session_state.pending_message = None

    process_chat(message)

    st.rerun()

# =====================================
# DOWNLOAD CHAT
# =====================================

if st.session_state.messages:

    st.divider()

    conversation_text = "\n\n".join(
        f"{message['role'].upper()}:\n{message['content']}"
        for message in st.session_state.messages
    )

    st.download_button(
        "📥 Download Conversation",
        data=conversation_text,
        file_name="AI_Conversation.txt",
        mime="text/plain",
        use_container_width=True
    )
