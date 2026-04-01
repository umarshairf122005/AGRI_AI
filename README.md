## 🌴 Agri AI Assistant

A multilingual AI-powered assistant designed specifically for farmers to help with agricultural queries, crop diagnosis, and farming advice. Built with Streamlit, this application supports voice input, text queries, image/video uploads for plant disease detection, and provides responses in multiple Indian languages.

## 🌴 Features

- **Multilingual Support**: Supports 18+ Indian languages including Hindi, Kannada, Tamil, Telugu, Malayalam, Marathi, Bengali, Gujarati, Punjabi, Urdu, and more
- **Voice Input**: Record and transcribe spoken queries using microphone
- **Text-to-Speech**: Get audio responses in your preferred language
- **Image Analysis**: Upload images of crops/plants for disease diagnosis and treatment recommendations
- **Video Analysis**: Upload videos for comprehensive analysis (extracts key frames for processing)
- **AI-Powered Responses**: Uses Google Gemini AI for intelligent agricultural advice
- **Chat History**: Stores and displays previous conversations
- **User-Friendly Interface**: Simple Streamlit web interface

## 🌴 Installation

### Prerequisites
- Python 3.8 or higher
- Google Gemini API key (configured in config.py)

### 🌴 Steps
1. Clone the repository:
   `ash
   git clone <repository-url>
   cd Agri_AI_Project
   `

2. Install dependencies:
   `ash
   pip install -r requirements.txt
   `

3. Configure your Google Gemini API key in config.py:
   `python
   genai.configure(api_key="YOUR_API_KEY_HERE")
   `

4. Run the application:
   `ash
   streamlit run app.py
   `

5. Open your browser and navigate to the provided local URL (usually http://localhost:8501)

## 🌴 Requirements

- streamlit
- google-generativeai
- openai-whisper
- pydub
- gtts
- opencv-python
- pillow
- streamlit-mic-recorder
- langdetect
- PyPDF2
- python-docx
- googletrans==4.0.0rc1

## 🌴 Usage

1. **Select Language**: Choose your preferred language from the dropdown menu
2. **Input Methods**:
   - **Voice**: Click the microphone button and speak your query
   - **Text**: Type your question in the text input field
   - **Image/Video**: Upload crop images or videos for diagnosis
3. **Get Advice**: Click "Get Advice" to receive AI-powered recommendations
4. **Audio Response**: Listen to the spoken response in your selected language
5. **View History**: Check previous conversations in the chat history section

## 🌴 Project Structure

`
Agri_AI_Project/
+-- app.py                 # Main Streamlit application
+-- config.py              # Configuration and API setup
+-- database.py            # Database operations for chat history
+-- requirements.txt       # Python dependencies
+-- temp_check.py          # Temporary check script
+-- temp_ok.py             # Temporary OK script
+-- assets/                # Static assets
+-- data/
�   +-- schemes.txt        # Agricultural schemes data
+-- utils/
    +-- rag_pipeline.py    # RAG pipeline utilities
    +-- rag.py             # Retrieval-Augmented Generation
    +-- speech.py          # Speech-to-text functionality
    +-- tts.py             # Text-to-speech functionality
    +-- vision.py          # Image/video analysis
`

## 🌴 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 🌴 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🌴 Support

For questions or support, please open an issue in the repository.
