import streamlit as st
import fitz
import google.generativeai as genai
import os
import io

try:
   
    GEMINI_API_KEY = st.secrets["GOOGLE_API_KEY"] 
except KeyError:
    st.error("🚨 GOOGLE_API_KEY not found in Streamlit Secrets. Please configure your key.")
    st.stop()
    
genai.configure(api_key=GEMINI_API_KEY)

def extract_text_from_pdf(uploaded_file):
    """Extracts text from an uploaded Streamlit PDF file."""
    try:
        
        pdf_stream = uploaded_file.read()
        doc = fitz.open(stream=pdf_stream, filetype="pdf")
        text = ""
        for page in doc:
            text += page.get_text()
        doc.close()
        return text, None
    except Exception as e:
        return None, f"Text extraction error: {e}"

def summarize_text_with_gemini(text):
    """Generates a summary using the Gemini API."""
    model = genai.GenerativeModel('gemini-2.5-flash')
    prompt = "Provide a comprehensive, concise, and professionally structured summary of the following document. Focus on the main points, arguments, and conclusions."
    
    # Use st.spinner for a nice loading indicator
    with st.spinner("🧠 Generating summary with Gemini AI..."):
        try:
            response = model.generate_content(f"{prompt}\n\n{text}")
            return response.text, None
        except Exception as e:
            return None, f"Gemini API error: {e}"

# --- Streamlit UI ---

st.set_page_config(
    page_title="Gemini PDF Summarizer",
    page_icon="📄✨",
    layout="centered"
)

st.title("📄✨ Gemini PDF Summarizer")
st.markdown("Upload your PDF and get a professional summary powered by Google's Gemini AI.")

uploaded_file = st.file_uploader("Upload a PDF Document", type="pdf")

if uploaded_file is not None:
    # Button to trigger the summarization process
    if st.button("Generate Summary", type="primary"):
        # 1. Extract Text
        document_text, extraction_error = extract_text_from_pdf(uploaded_file)
        
        if extraction_error:
            st.error(f"Failed to extract text: {extraction_error}")
            st.stop()
            
        # 2. Check for large file and warn (optional)
        if len(document_text) > 100000: # Example size check
            st.warning("⚠️ Document is very long. Summarization may take longer or fail due to context limits.")

        # 3. Summarize Text
        summary, summarization_error = summarize_text_with_gemini(document_text)

        if summarization_error:
            st.error(f"Failed to generate summary: {summarization_error}")
        else:
            st.success("✅ Summary Generated Successfully!")
            st.subheader("Summary Result")
            # Display the summary in a clean text area
            st.text_area(label="", value=summary, height=400, key="summary_output")
            st.balloons()