import streamlit as st
import hashlib
from google import genai

st.set_page_config(
    page_title="Contract Analyzer",
    page_icon=":page_facing_up:",
    layout="wide",
)

st.markdown(
    """
    <style>
    .stApp {
        background: #f4f7fb;
    }
    [data-testid="stSidebar"] {
        background: #ffffff;
        border-right: 1px solid #e5eaf1;
    }
    .main .block-container {
        max-width: 900px;
        padding-top: 2.5rem;
    }
    .hero {
        background: linear-gradient(135deg, #172f55, #355d9a);
        color: white;
        border-radius: 18px;
        padding: 2rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 30px rgba(23, 47, 85, 0.14);
    }
    .hero h1 {
        margin: 0 0 0.35rem 0;
        font-size: 2.2rem;
    }
    .hero p {
        margin: 0;
        color: #dce7f7;
        font-size: 1.05rem;
    }
    [data-testid="stButton"] button {
        width: 100%;
        border-radius: 10px;
        min-height: 48px;
        border: 1px solid #d7dfeb;
        background: white;
        color: #18375c;
        font-weight: 600;
    }
    [data-testid="stButton"] button:hover {
        border-color: #355d9a;
        color: #355d9a;
    }
    .result-card {
        background: white;
        border: 1px solid #e5eaf1;
        border-radius: 14px;
        padding: 1.25rem 1.4rem;
        margin-top: 1rem;
        box-shadow: 0 4px 14px rgba(31, 45, 61, 0.05);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
        <h1>Contract Analyzer</h1>
        <p>Upload a contract and quickly summarize it, review unusual clauses, or ask a custom question.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

pdf_file = st.sidebar.file_uploader(
    "Upload contract",
    type="pdf",
    help="Choose a PDF document to analyze.",
)
st.sidebar.markdown("**This app does not provide binding legal advice.**")

client = genai.Client()

if pdf_file is not None:
    try:
        file_signature = hashlib.sha256(pdf_file.getvalue()).hexdigest()

        if (
            "uploaded_document" not in st.session_state
            or st.session_state.uploaded_document["signature"] != file_signature
        ):
            with st.spinner("Preparing document..."):
                uploaded_file = client.files.upload(
                    file=pdf_file,
                    config={"mime_type": "application/pdf"}
                )
            st.session_state.uploaded_document = {
                "signature": file_signature,
                "uri": uploaded_file.uri,
                "mime_type": uploaded_file.mime_type,
            }

        uploaded_document = st.session_state.uploaded_document

        st.caption(f"Selected: **{pdf_file.name}**")
        summarize_col, clauses_col = st.columns(2, gap="small")

        if summarize_col.button("Summarize Document"):
            with st.spinner("Analyzing document..."):
                interaction = client.interactions.create(
                    model="gemini-3.5-flash-lite",
                    input=[
                        {"type": "document", "uri": uploaded_document["uri"], "mime_type": uploaded_document["mime_type"]},
                        {"type": "text", "text": "Summarize this document"}
                    ]
                )
            st.markdown('<div class="result-card"><h3>Contract summary</h3>', unsafe_allow_html=True)
            st.write(interaction.output_text)
            st.markdown("</div>", unsafe_allow_html=True)

        elif clauses_col.button("List unusual clauses"):
            with st.spinner("Analyzing document..."):
                interaction = client.interactions.create(
                    model="gemini-3.5-flash-lite",
                    input=[
                        {"type": "document", "uri": uploaded_document["uri"], "mime_type": uploaded_document["mime_type"]},
                        {"type": "text", "text": "List unusual clauses in this document"}
                    ]
                )
            st.markdown('<div class="result-card"><h3>Unusual clauses</h3>', unsafe_allow_html=True)
            st.write(interaction.output_text)
            st.markdown("</div>", unsafe_allow_html=True)

        st.divider()
        st.subheader("Ask a question")
        custom_question = st.text_area(
            "Question",
            placeholder="What is the notice period for termination?",
            height=100,
            label_visibility="collapsed",
        )
        if st.button("Ask question", type="primary") and custom_question.strip():
            with st.spinner("Analyzing document..."):
                interaction = client.interactions.create(
                    model="gemini-3.5-flash-lite",
                    input=[
                        {"type": "document", "uri": uploaded_document["uri"], "mime_type": uploaded_document["mime_type"]},
                        {"type": "text", "text": custom_question.strip()}
                    ]
                )
            st.markdown('<div class="result-card"><h3>Answer</h3>', unsafe_allow_html=True)
            st.write(interaction.output_text)
            st.markdown("</div>", unsafe_allow_html=True)
    except Exception as e:
        st.error(f"An error occurred: {e}")

