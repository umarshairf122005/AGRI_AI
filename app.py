import streamlit as st
from streamlit_mic_recorder import mic_recorder
import PIL.Image
import cv2
from langdetect import detect

from utils.speech import speech_to_text
from utils.tts import text_to_speech
from utils.vision import get_response
from database import init_db, save_chat, get_chats

init_db()

st.set_page_config(page_title="Agri AI Assistant")
st.title("🌾 Farmer AI Assistant")

# Initialize session state for image
if 'image' not in st.session_state:
    st.session_state['image'] = None

# 🌍 Language select (supporting wide Indian language set)
lang_options = {
    "English": "en",
    "Hindi": "hi",
    "Kannada": "kn",
    "Tamil": "ta",
    "Telugu": "te",
    "Malayalam": "ml",
    "Marathi": "mr",
    "Bengali": "bn",
    "Gujarati": "gu",
    "Punjabi": "pa",
    "Urdu": "ur",
    "Assamese": "as",
    "Odia": "or",
    "Sanskrit": "sa",
    "Punjabi (Gurmukhi)": "pa",
    "Dogri": "doi",
    "Bodo": "brx",
    "Manipuri (Meitei)": "mni",
    "Kashmiri": "ks",
    "Sindhi": "sd",
    "Nepali": "ne",
    "Santali": "sat"
}
lang_name = st.selectbox("Select Language", list(lang_options.keys()), index=0)
lang = lang_options[lang_name]

# 🎤 Voice input
audio = mic_recorder(start_prompt="🎤 Speak", stop_prompt="Stop")

spoken_text = ""
if audio:
    spoken_text = speech_to_text(audio["bytes"])
    st.success(f"You said: {spoken_text}")

# ⌨️ Text input
text_input = st.text_input("Type your question")

final_input = spoken_text if spoken_text else text_input

# 🖼️ Image
uploaded_image = st.file_uploader("Upload image", type=["jpg","png"])
if uploaded_image:
    image = PIL.Image.open(uploaded_image)
    st.session_state['image'] = image
    st.session_state['media_type'] = 'image'
    st.image(image)

# 🎥 Video
uploaded_video = st.file_uploader("Upload video", type=["mp4"])
if uploaded_video:
    with open("temp.mp4","wb") as f:
        f.write(uploaded_video.read())

    cap = cv2.VideoCapture("temp.mp4")
    frames = []
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if total_frames > 0:
        step = max(1, total_frames // 5)  # Extract up to 5 frames
        for i in range(0, total_frames, step):
            cap.set(cv2.CAP_PROP_POS_FRAMES, i)
            ret, frame = cap.read()
            if ret:
                frames.append(PIL.Image.fromarray(frame))
            if len(frames) >= 5:
                break
    cap.release()

    if frames:
        st.session_state['image'] = frames  # Store as list
        st.session_state['media_type'] = 'video'
        for img in frames:
            st.image(img)
    else:
        st.error("Could not extract frames from video")

# Display current image if exists
if st.session_state['image']:
    media_type = st.session_state.get('media_type', 'image')
    st.subheader(f"Current {media_type.capitalize()}:")
    if media_type == 'video':
        for img in st.session_state['image']:
            st.image(img)
    else:
        st.image(st.session_state['image'])

# Clear image button
if st.button("Clear Image/Video"):
    st.session_state['image'] = None
    st.session_state['media_type'] = None
    st.rerun()

# 🚀 Ask
if st.button("Get Advice"):
    query = final_input.strip() if final_input else ""
    if not query and st.session_state.get('image'):
        query = "Identify the agricultural issue seen in the uploaded image/video and recommend diagnosis + a step-by-step solution."

    if not query:
        st.warning("Please type a question, speak a query, or upload image/video to diagnose.")
    else:
        response = get_response(query, st.session_state.get('image'), lang)

        save_chat(query, response)

        st.write(response)

        audio_file = text_to_speech(response, lang)
        st.audio(audio_file)

# 📜 History
st.subheader("Previous Chats")

for chat in get_chats()[:5]:
    st.write(f"Q: {chat[1]}")
    st.write(f"A: {chat[2]}")
    st.write("---")