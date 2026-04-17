import google.generativeai as genai

genai.configure(api_key="Your_API_Key")

model = genai.GenerativeModel("gemini-2.5-flash")
