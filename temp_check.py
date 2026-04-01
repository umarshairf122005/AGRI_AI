from gtts.lang import tts_langs
langs = tts_langs()
needed=['hi','kn','ta','te','ml','mr','bn','gu','pa','ur','or','as','ka','ne','sa','sd']
print({k:k in langs for k in needed})
print([k for k in needed if k in langs])