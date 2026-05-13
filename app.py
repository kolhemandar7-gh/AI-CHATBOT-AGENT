
import streamlit as st
import requests
import speech_recognition as sr
import tempfile

from audio_recorder_streamlit import audio_recorder

# ======================================================
# PAGE CONFIG
# ======================================================

st.set_page_config(
    page_title="AI Agent Dashboard",
    page_icon="🤖",
    layout="wide"
)

# ======================================================
# CSS
# ======================================================

st.markdown("""
<style>

/* MAIN */

.main {
    background-color: #0E1117;
}

/* HEADER */

.centered-title {
    text-align: center;
    font-size: 3rem;
    font-weight: bold;
    margin-bottom: 10px;
    color: white;
}

.centered-subtitle {
    text-align: center;
    margin-bottom: 25px;
    color: gray;
}

/* CHAT AREA */

.chat-wrapper {
    padding-bottom: 150px;
}

/* FIXED INPUT BAR */

.fixed-bottom-bar {
    position: fixed;
    bottom: 15px;
    left: 50%;
    transform: translateX(-50%);
    width: 70%;
    background-color: #0E1117;
    padding: 10px;
    z-index: 999999;
}

/* INPUT FIELD */

.stTextInput input {
    background-color: #262730 !important;
    color: white !important;
    border: 1px solid #444 !important;
    border-radius: 12px !important;
    height: 45px !important;
}

/* BUTTONS */

.stButton button {
    height: 45px;
    border-radius: 12px;
    width: 100%;
}

/* SPACE BELOW CHAT */

.block-container {
    padding-bottom: 170px;
}

</style>
""", unsafe_allow_html=True)

# ======================================================
# HEADER
# ======================================================

st.markdown(
    '<div class="centered-title">🤖 Multi-Model AI Agent</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="centered-subtitle">Chat using Text or Voice</div>',
    unsafe_allow_html=True
)

# ======================================================
# SESSION STATE
# ======================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "voice_text" not in st.session_state:
    st.session_state.voice_text = ""

if "show_voice_text" not in st.session_state:
    st.session_state.show_voice_text = False

# ======================================================
# SIDEBAR
# ======================================================

with st.sidebar:

    st.header("Configuration")

    model_provider = st.selectbox(
        "Provider",
        ["Groq"]
    )

    model_name = st.selectbox(
        "Model",
        ["llama-3.1-8b-instant"]
    )

    allow_search = st.toggle(
        "Enable Web Search",
        value=False
    )

    system_prompt = st.text_area(
        "System Prompt",
        value="You are a helpful AI assistant."
    )

    if st.button("Clear Chat"):

        st.session_state.messages = []
        st.session_state.voice_text = ""
        st.session_state.show_voice_text = False

        st.rerun()

# ======================================================
# DISPLAY CHAT
# ======================================================

st.markdown('<div class="chat-wrapper">', unsafe_allow_html=True)

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

st.markdown('</div>', unsafe_allow_html=True)

# ======================================================
# FIXED BOTTOM INPUT BAR
# ======================================================

st.markdown('<div class="fixed-bottom-bar">', unsafe_allow_html=True)

# ======================================================
# CHAT FORM (FIXED)
# ======================================================

with st.form("chat_form", clear_on_submit=True):

    col1, col2, col3 = st.columns([8, 1, 1])

    # ======================================================
    # TEXT INPUT
    # ======================================================

    with col1:

        typed_prompt = st.text_input(
            "Message",
            placeholder="Type your message...",
            label_visibility="collapsed",
            key="typed_prompt"
        )

    # ======================================================
    # MIC BUTTON
    # ======================================================

    with col2:

        audio_bytes = audio_recorder(
            text="",
            icon_name="microphone",
            icon_size="2x",
            key="recorder"
        )

    # ======================================================
    # SEND BUTTON
    # ======================================================

    with col3:

        send_btn = st.form_submit_button("➤")

st.markdown('</div>', unsafe_allow_html=True)

# ======================================================
# SPEECH TO TEXT
# ======================================================

if audio_bytes:

    try:

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".wav"
        ) as temp_audio:

            temp_audio.write(audio_bytes)
            temp_audio_path = temp_audio.name

        recognizer = sr.Recognizer()

        with sr.AudioFile(temp_audio_path) as source:

            audio_data = recognizer.record(source)

        recognized_text = recognizer.recognize_google(audio_data)

        st.session_state.voice_text = recognized_text
        st.session_state.show_voice_text = True

    except Exception as e:

        st.error(f"Speech Recognition Error: {e}")

# ======================================================
# SHOW RECOGNIZED TEXT
# ======================================================

if (
    st.session_state.show_voice_text
    and not send_btn
):

    st.success(
        f"Recognized: {st.session_state.voice_text}"
    )

# ======================================================
# FINAL PROMPT
# ======================================================

final_prompt = None

if send_btn:

    # PRIORITY TO TYPED TEXT

    if typed_prompt.strip():

        final_prompt = typed_prompt

    elif st.session_state.voice_text.strip():

        final_prompt = st.session_state.voice_text

# ======================================================
# SEND MESSAGE
# ======================================================

if final_prompt:

    # USER MESSAGE

    st.session_state.messages.append({
        "role": "user",
        "content": final_prompt
    })

    payload = {
        "model_name": model_name,
        "model_provider": model_provider,
        "system_prompt": system_prompt,
        "messages": [final_prompt],
        "allow_search": allow_search
    }

    try:

        with st.spinner("Thinking..."):

            response = requests.post(
                "https://ai-chatbot-agent-ee77.onrender.com/chat",
                json=payload
            )

            data = response.json()

        if "error" in data:

            st.error(data["error"])

        else:

            ai_response = data["response"]

            st.session_state.messages.append({
                "role": "assistant",
                "content": ai_response
            })

            # CLEAR VOICE INPUTS ONLY

            st.session_state.voice_text = ""
            st.session_state.show_voice_text = False

            st.rerun()

    except Exception as e:

        st.error(f"Error: {e}")
