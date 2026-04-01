import google.generativeai as genai

genai.configure(api_key="AIzaSyCRJ6rWTEf8lEUWIzW3Ntm1On3aishWpQc")

model = genai.GenerativeModel("gemini-2.5-flash")