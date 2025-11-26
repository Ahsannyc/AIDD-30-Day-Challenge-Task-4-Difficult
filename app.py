import os
import streamlit as st
import asyncio
import nest_asyncio
import google.generativeai as genai
from pypdf import PdfReader
from dotenv import load_dotenv
from agent_logic import get_summary, get_quiz

nest_asyncio.apply()

# Load environment variables immediately, overriding system defaults if necessary
# Check .gemini/.env first.
dotenv_path = os.path.join(os.getcwd(), ".gemini", ".env")
load_dotenv(dotenv_path, override=True)
# Then check standard .env
load_dotenv(override=True)

# Configure Gemini API
gemini_api_key = os.getenv("GEMINI_API_KEY")
if gemini_api_key:
    genai.configure(api_key=gemini_api_key)
else:
    st.error(
        "GEMINI_API_KEY not found in environment variables. "
        "Please add it to your .env file."
    )


st.set_page_config(page_title="Study Notes & Quiz Agent", layout="wide")


st.title("📚 Study Notes Summarizer & Quiz Generator")
st.markdown(
    "Upload a PDF to generate a summary and test your knowledge with a quiz."
)

# Initialize Session State
if "pdf_text" not in st.session_state:
    st.session_state.pdf_text = ""
if "summary" not in st.session_state:
    st.session_state.summary = ""
if "quiz" not in st.session_state:
    st.session_state.quiz = ""


def extract_text_from_pdf(uploaded_file):
    try:
        pdf_reader = PdfReader(uploaded_file)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() or ""
        return text
    except Exception as e:
        st.error(f"Error extracting text: "
                 f"{e}")
        return None


uploaded_file = st.file_uploader("Upload your PDF Study Material", type=["pdf"])

if uploaded_file is not None:
    # Check if it's a new file
    file_key = (
        f"file_{uploaded_file.name}_{uploaded_file.size}"
    )
    if (
        "file_key" not in st.session_state
        or st.session_state.file_key != file_key
    ):
        st.session_state.file_key = file_key
        st.session_state.summary = ""
        st.session_state.quiz = ""
        st.session_state.pdf_text = ""
        
        with st.spinner(
            "Extracting text from PDF..."
        ):
            text = extract_text_from_pdf(uploaded_file)
            if text:
                st.session_state.pdf_text = text
                st.success("PDF loaded successfully!")
            else:
                st.error("Could not extract text from "
                         "the uploaded PDF.")
    
    if st.session_state.pdf_text:
        with st.expander("View Extracted Text"):
            st.text(st.session_state.pdf_text[:1000] + "...")


# Placeholder for Agent interactions
if st.session_state.pdf_text:
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("📝 Summarize Notes"):
            if not st.session_state.pdf_text:
                st.warning("Please upload a PDF first.")
            else:
                with st.spinner("Generating Summary..."):
                    # Run async function
                    summary_result = asyncio.run(get_summary(st.session_state.pdf_text))
                    st.session_state.summary = summary_result
                    st.rerun()  # Rerun to update state and unlock quiz button
    
    with col2:
        # Quiz button enabled only if summary exists, per requirements
        if st.session_state.summary:
            if st.button("❓ Create Quiz"):
                with st.spinner("Generating Quiz..."):
                    # Run async function
                    quiz_result = asyncio.run(get_quiz(st.session_state.pdf_text))
                    st.session_state.quiz = quiz_result
                    st.rerun()
        else:
            st.button(
                "❓ Create Quiz", disabled=True,
                help="Summarize first to unlock quiz!"
            )

    if st.session_state.summary:
        st.markdown("### 📝 Summary")
        st.container(border=True).markdown(
            st.session_state.summary
        )

    if st.session_state.quiz:
        st.markdown("### ❓ Quiz")
        st.container(border=True).markdown(
            st.session_state.quiz
        )

