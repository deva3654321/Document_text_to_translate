import streamlit as st
import pdfplumber
from docx import Document
from deep_translator import GoogleTranslator
import io

st.set_page_config(page_title="Document Text Translator", layout="wide")
st.title("📄 Fast Document Text Extractor & Translator")
st.write("Optimized chunk-based processing for lightning-fast structural translation!")

# Sidebar for language selection
st.sidebar.header("Translation Settings")
langs_dict = GoogleTranslator().get_supported_languages(as_dict=True)

default_lang = "spanish" if "spanish" in langs_dict else list(langs_dict.keys())[0]
target_lang = st.sidebar.selectbox("Select Target Language", list(langs_dict.keys()), index=list(langs_dict.keys()).index(default_lang))

uploaded_file = st.file_uploader("Choose a document...", type=["pdf", "docx"])

if uploaded_file is not None:
    col1, col2 = st.columns(2)
    
    extracted_lines = []
    file_type = uploaded_file.name.split(".")[-1].lower()
    
    with st.spinner("Extracting text structure..."):
        try:
            if file_type == "pdf":
                with pdfplumber.open(uploaded_file) as pdf:
                    for page in pdf.pages:
                        text = page.extract_text(layout=True)
                        if text:
                            extracted_lines.extend(text.split("\n"))
            
            elif file_type == "docx":
                doc = Document(io.BytesIO(uploaded_file.read()))
                for paragraph in doc.paragraphs:
                    extracted_lines.extend(paragraph.text.split("\n"))
                    
        except Exception as e:
            st.error(f"Error reading document: {e}")

    if extracted_lines:
        original_text_layout = "\n".join(extracted_lines)

        # 1. Display Original Document Layout
        with col1:
            st.subheader("📝 Original Document Layout")
            st.code(original_text_layout, language="text")

        # 2. Optimized Fast Batch Translation Engine
        with col2:
            st.subheader("🔮 Translated Document Layout")
            
            with st.spinner(f"Translating to {target_lang.title()} (Fast Batch Mode)..."):
                translator = GoogleTranslator(source='auto', target=langs_dict[target_lang])
                
                translated_lines = []
                current_batch = []
                char_count = 0
                
                # Google Translate allows up to 5000 characters per single request
                MAX_CHARS = 4000 

                for line in extracted_lines:
                    # If adding this line exceeds the safe API limit, translate the current batch
                    if char_count + len(line) + 1 > MAX_CHARS:
                        if current_batch:
                            batch_text = "\n".join(current_batch)
                            try:
                                translated_batch = translator.translate(batch_text)
                                translated_lines.extend(translated_batch.split("\n"))
                            except Exception:
                                translated_lines.extend(current_batch) # Fallback to original layout on failure
                            current_batch = []
                            char_count = 0
                    
                    current_batch.append(line)
                    char_count += len(line) + 1
                
                # Translate any remaining text left over in the final batch
                if current_batch:
                    batch_text = "\n".join(current_batch)
                    try:
                        translated_batch = translator.translate(batch_text)
                        translated_lines.extend(translated_batch.split("\n"))
                    except Exception:
                        translated_lines.extend(current_batch)

                translated_text_layout = "\n".join(translated_lines)
                st.code(translated_text_layout, language="text")
    else:
        st.warning("⚠️ No extractable text found in this document.")