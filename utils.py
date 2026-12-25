import io
from deep_translator import GoogleTranslator
from gtts import gTTS
from pypdf import PdfReader
from docx import Document
from langdetect import detect_langs

def get_supported_languages():
    langs_dict = GoogleTranslator().get_supported_languages(as_dict=True)
    # Capitalize display names
    return {name.title(): code for name, code in langs_dict.items()}

def translate_text_chunked(text, src_code="auto", tgt_code="hi", chunk_size=4500):
    if not text.strip():
        return ""
    translator = GoogleTranslator(source=src_code, target=tgt_code)
    if len(text) <= chunk_size:
        return translator.translate(text)
    
    # Split safely by paragraphs/chunks to respect API limits
    paragraphs = text.split("\n")
    translated_parts = []
    current_chunk = ""
    
    for para in paragraphs:
        if len(current_chunk) + len(para) + 1 <= chunk_size:
            current_chunk += para + "\n"
        else:
            if current_chunk.strip():
                translated_parts.append(translator.translate(current_chunk.strip()))
            current_chunk = para + "\n"
    if current_chunk.strip():
        translated_parts.append(translator.translate(current_chunk.strip()))
    return "\n\n".join(translated_parts)

def detect_language_confidence(text):
    try:
        if len(text.strip()) < 3:
            return "Unknown", 0.0
        results = detect_langs(text)
        if results:
            top = results[0]
            return top.lang.upper(), round(top.prob * 100, 1)
    except Exception:
        pass
    return "Unknown", 0.0

def text_to_speech_bytes(text, lang_code):
    tts = gTTS(text=text, lang=lang_code)
    fp = io.BytesIO()
    tts.write_to_fp(fp)
    fp.seek(0)
    return fp

def extract_text_from_file(uploaded_file):
    name = uploaded_file.name.lower()
    if name.endswith(".txt"):
        return uploaded_file.read().decode("utf-8", errors="ignore")
    elif name.endswith(".pdf"):
        reader = PdfReader(uploaded_file)
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n\n".join(pages)
    elif name.endswith(".docx"):
        doc = Document(uploaded_file)
        return "\n".join([p.text for p in doc.paragraphs])
    return ""

def create_docx_bytes(text):
    doc = Document()
    for para in text.split("\n"):
        doc.add_paragraph(para)
    fp = io.BytesIO()
    doc.save(fp)
    fp.seek(0)
    return fp

def analyze_text(text):
    words = text.split()
    word_count = len(words)
    char_count = len(text)
    # Average speaking rate ~130 words per minute
    speaking_sec = round((word_count / 130) * 60) if word_count else 0
    return word_count, char_count, speaking_sec
