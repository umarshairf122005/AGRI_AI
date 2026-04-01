import whisper
import tempfile
import io
from pydub import AudioSegment
import streamlit as st

AudioSegment.converter = r"./ffmpeg.exe"
AudioSegment.ffprobe   = r"./ffprobe.exe"

@st.cache_resource
def load_whisper_model():
    return whisper.load_model("base")

model = load_whisper_model()

def speech_to_text(audio_bytes):
    try:
        audio = AudioSegment.from_file(io.BytesIO(audio_bytes))
    except Exception as ex:
        st.error("Unable to decode audio input. Please try again.")
        return ""

    # Reject empty or too-short audio to avoid whisper shape errors.
    if len(audio) == 0 or audio.duration_seconds < 0.1:
        st.warning("No speech detected. Please speak clearly and try again.")
        return ""

    # Normalize audio for whisper.
    audio = audio.set_frame_rate(16000).set_channels(1).set_sample_width(2)

    temp = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
    audio.export(temp.name, format="wav")

    try:
        result = model.transcribe(temp.name, fp16=False)
        return result.get("text", "").strip()
    except Exception as ex:
        st.error(f"Speech transcription failed: {ex}")
        return ""