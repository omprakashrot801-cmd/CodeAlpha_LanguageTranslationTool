import streamlit as st
from database import init_db, save_translation, get_history, clear_history
from utils import (
    get_supported_languages,
    translate_text_chunked,
    detect_language_confidence,
    text_to_speech_bytes,
    extract_text_from_file,
    create_docx_bytes,
    analyze_text,
)

# Initialize SQLite Database
init_db()

# Page Config
st.set_page_config(
    page_title="AI Translation Suite Pro",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Modern SaaS Look
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 800;
        background: linear-gradient(90deg, #1E88E5, #7E57C2);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0;
    }
    .sub-header {
        color: #666;
        font-size: 1rem;
        margin-top: 0;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background-color: #f8f9fa;
        border: 1px solid #e9ecef;
        border-radius: 10px;
        padding: 12px 16px;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# Cache supported languages
@st.cache_data
def load_languages():
    return get_supported_languages()

name_to_code = load_languages()
lang_names = list(name_to_code.keys())

# Sidebar Navigation
with st.sidebar:
    st.markdown("## 🌐 AI Translator Pro")
    st.caption("CodeAlpha AI Internship – Task 1 (Enterprise Edition)")
    st.divider()
    
    page = st.radio(
        "Navigation",
        [
            "🔤 Single Translator",
            "⚡ Multi-Language Batch",
            "📄 Document Translator",
            "📜 History & Analytics"
        ]
    )
    
    st.divider()
    st.info(
        "**Features Included:**\n"
        "- Auto-detect with confidence\n"
        "- PDF / DOCX / TXT translation\n"
        "- Batch multi-language output\n"
        "- Text-to-Speech (MP3)\n"
        "- SQLite history & CSV export"
    )

# Main Title
st.markdown("<h1 class='main-header'>AI Translation Suite Pro</h1>", unsafe_allow_html=True)
st.markdown("<p class='sub-header'>Multi-format, Batch & Speech-Enabled Neural Translation Dashboard</p>", unsafe_allow_html=True)

# ==========================================
# PAGE 1: SINGLE TRANSLATOR
# ==========================================
if page == "🔤 Single Translator":
    col_src, col_tgt = st.columns(2)
    with col_src:
        src_display = st.selectbox("Source Language", ["Auto Detect"] + lang_names, index=0)
    with col_tgt:
        default_idx = lang_names.index("Hindi") if "Hindi" in lang_names else 0
        tgt_display = st.selectbox("Target Language", lang_names, index=default_idx)

    input_text = st.text_area("Enter Text to Translate", height=160, placeholder="Type or paste your text here...")

    if input_text.strip():
        words, chars, sec = analyze_text(input_text)
        det_lang, conf = detect_language_confidence(input_text)
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Words", words)
        m2.metric("Characters", chars)
        m3.metric("Est. Speaking Time", f"{sec}s")
        m4.metric("Detected Lang", f"{det_lang} ({conf}%)")

    if st.button("🚀 Translate Now", type="primary", use_container_width=True):
        if not input_text.strip():
            st.warning("Please enter some text first.")
        else:
            src_code = "auto" if src_display == "Auto Detect" else name_to_code[src_display]
            tgt_code = name_to_code[tgt_display]
            with st.spinner("Translating..."):
                try:
                    result = translate_text_chunked(input_text, src_code, tgt_code)
                    st.session_state["last_single_result"] = result
                    st.session_state["last_single_lang"] = tgt_code
                    st.session_state["last_single_name"] = tgt_display
                    save_translation("Single", src_display, tgt_display, input_text, result)
                except Exception as e:
                    st.error(f"Translation error: {e}")

    if "last_single_result" in st.session_state and st.session_state["last_single_result"]:
        st.divider()
        st.subheader(f"Translated Output ({st.session_state['last_single_name']})")
        st.code(st.session_state["last_single_result"], language=None)
        
        c1, c2 = st.columns([1, 3])
        with c1:
            if st.button("🔊 Listen (Audio)"):
                try:
                    audio_fp = text_to_speech_bytes(
                        st.session_state["last_single_result"],
                        st.session_state["last_single_lang"]
                    )
                    st.audio(audio_fp, format="audio/mp3")
                except Exception:
                    st.warning("Audio not supported for this language.")

# ==========================================
# PAGE 2: MULTI-LANGUAGE BATCH
# ==========================================
elif page == "⚡ Multi-Language Batch":
    st.subheader("Translate Once → Output in Multiple Languages")
    batch_text = st.text_area("Enter Source Text", height=140, placeholder="Hello, welcome to my AI Translation Suite!")
    
    default_targets = [l for l in ["Hindi", "French", "Spanish", "German"] if l in lang_names]
    selected_targets = st.multiselect("Select Target Languages (up to 6 recommended)", lang_names, default=default_targets)

    if st.button("⚡ Translate All", type="primary", use_container_width=True):
        if not batch_text.strip() or not selected_targets:
            st.warning("Please enter text and select at least one target language.")
        else:
            progress = st.progress(0)
            results = {}
            for idx, lang_name in enumerate(selected_targets):
                code = name_to_code[lang_name]
                try:
                    res = translate_text_chunked(batch_text, "auto", code)
                    results[lang_name] = res
                    save_translation("Batch", "Auto Detect", lang_name, batch_text, res)
                except Exception as e:
                    results[lang_name] = f"Error: {e}"
                progress.progress((idx + 1) / len(selected_targets))
            
            st.divider()
            cols = st.columns(2)
            for i, (lang_name, res) in enumerate(results.items()):
                with cols[i % 2]:
                    st.markdown(f"**{lang_name}**")
                    st.code(res, language=None)

# ==========================================
# PAGE 3: DOCUMENT TRANSLATOR
# ==========================================
elif page == "📄 Document Translator":
    st.subheader("Upload & Translate PDF, DOCX, or TXT Files")
    uploaded_file = st.file_uploader("Choose a file", type=["pdf", "docx", "txt"])
    
    default_idx = lang_names.index("Hindi") if "Hindi" in lang_names else 0
    doc_target = st.selectbox("Target Language for Document", lang_names, index=default_idx)

    if uploaded_file is not None:
        if st.button("📄 Extract & Translate Document", type="primary", use_container_width=True):
            with st.spinner("Extracting text and translating document..."):
                try:
                    extracted = extract_text_from_file(uploaded_file)
                    if not extracted.strip():
                        st.warning("Could not extract readable text from this file.")
                    else:
                        tgt_code = name_to_code[doc_target]
                        translated_doc = translate_text_chunked(extracted, "auto", tgt_code)
                        save_translation("Document", "Auto Detect", doc_target, extracted[:300] + "...", translated_doc[:300] + "...")
                        
                        st.success("Document translated successfully!")
                        with st.expander("Preview Extracted Original Text"):
                            st.text_area("Original", extracted, height=180)
                        
                        st.text_area("Translated Preview", translated_doc, height=220)
                        
                        d1, d2 = st.columns(2)
                        with d1:
                            st.download_button(
                                "⬇️ Download as TXT",
                                data=translated_doc.encode("utf-8"),
                                file_name=f"translated_{doc_target}.txt",
                                mime="text/plain",
                                use_container_width=True
                            )
                        with d2:
                            docx_bytes = create_docx_bytes(translated_doc)
                            st.download_button(
                                "⬇️ Download as DOCX",
                                data=docx_bytes,
                                file_name=f"translated_{doc_target}.docx",
                                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                                use_container_width=True
                            )
                except Exception as e:
                    st.error(f"Error processing document: {e}")

# ==========================================
# PAGE 4: HISTORY & ANALYTICS
# ==========================================
elif page == "📜 History & Analytics":
    st.subheader("Saved Translation History (SQLite)")
    search = st.text_input("🔍 Search history (text or language)...")
    df = get_history(search)

    if df.empty:
        st.info("No translation history found yet. Translate something to see it here!")
    else:
        c1, c2 = st.columns(2)
        c1.metric("Total Saved Translations", len(df))
        c2.metric("Unique Target Languages", df["target_lang"].nunique())

        st.dataframe(df, use_container_width=True, hide_index=True)

        csv_data = df.to_csv(index=False).encode("utf-8")
        b1, b2 = st.columns(2)
        with b1:
            st.download_button(
                "📥 Export History to CSV",
                data=csv_data,
                file_name="translation_history.csv",
                mime="text/csv",
                use_container_width=True
            )
        with b2:
            if st.button("🗑️ Clear All History", use_container_width=True):
                clear_history()
                st.rerun()
