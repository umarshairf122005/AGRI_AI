from gtts import gTTS
from gtts.lang import tts_langs
import tempfile

# gTTS supports a subset of languages, build a fallback map when needed.
SUPPORTED_LANGS = tts_langs()
LANG_FALLBACK = {
    "doi": "hi",    # dogri fallback to hindi
    "brx": "hi",    # bodo fallback to hindi
    "mni": "hi",    # manipuri fallback to hindi
    "ks": "hi",     # kashmiri fallback to hindi
    "sd": "ur",     # sindhi fallback to urdu
    "sat": "hi",    # santali fallback to hindi
    "or": "hi",     # odia fallback to hindi
    "as": "hi",     # assamese fallback to hindi
    "sa": "hi"      # sanskrit fallback to hindi
}


def text_to_speech(text, lang="en"):
    target_lang = lang
    if target_lang not in SUPPORTED_LANGS:
        target_lang = LANG_FALLBACK.get(lang, "en")

    tts = gTTS(text=text, lang=target_lang)
    file = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
    tts.save(file.name)
    return file.name