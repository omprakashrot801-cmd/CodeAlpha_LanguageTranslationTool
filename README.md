# AI Translation Suite Pro (CodeAlpha Task 1)

An enterprise-grade, multi-page **Language Translation Tool** built with **Python**, **Streamlit**, **SQLite**, **Google Translator (`deep-translator`)**, **gTTS**, **pypdf**, **python-docx**, and **langdetect**.

## Features
1. **Single Translator:** Auto-detect language with confidence score, text analytics (word/character count & speaking time), copy-ready output, and Text-to-Speech (MP3) audio playback.
2. **Multi-Language Batch:** Translate a single input into multiple languages simultaneously (e.g., Hindi, French, Spanish, German).
3. **Document Translator:** Upload **PDF**, **DOCX**, or **TXT** files, extract content automatically, translate in safe chunks, and download the result as `.txt` or `.docx`.
4. **History & Analytics:** Persistent local **SQLite** database with search filtering, basic analytics, and one-click **CSV** export.

## How to Run Locally
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Launch the dashboard:
   ```bash
   streamlit run app.py
   ```
