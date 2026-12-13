
import streamlit as st
from io import BytesIO
from pypdf import PdfReader
from google import genai
from google.genai import types

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="DocuEase | AI Document Assistant",
    page_icon="📄",
    layout="wide"
)

# --------------------------------------------------
# DESIGN
# --------------------------------------------------

st.markdown("""
<style>
.stApp {
    background: #F4F7FB;
}
.block-container {
    max-width: 1150px;
    padding-top: 2rem;
    padding-bottom: 2rem;
}
[data-testid="stSidebar"] {
    background: #10233F;
}
[data-testid="stSidebar"] * {
    color: #FFFFFF;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label {
    padding: 8px 5px;
}
.hero {
    background: linear-gradient(120deg, #10233F, #176F78);
    padding: 32px;
    border-radius: 18px;
    color: white;
    margin-bottom: 25px;
}
.hero h1 {
    color: white;
    font-size: 38px;
}
.hero p {
    color: #D8E8F1;
    font-size: 16px;
}
.section-title {
    color: #173451;
    font-size: 25px;
    font-weight: 700;
    margin-bottom: 5px;
}
.section-description {
    color: #718096;
    font-size: 14px;
    margin-bottom: 20px;
}
.stButton > button {
    background: #176F78;
    color: white;
    border: none;
    border-radius: 9px;
    padding: 10px 18px;
    font-weight: 600;
    min-height: 42px;
}
.stButton > button:hover {
    background: #10545D;
    color: white;
    border: none;
}
[data-testid="stFileUploader"] {
    background: white;
    border: 1px dashed #A8BBCB;
    border-radius: 12px;
    padding: 15px;
}
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: white;
    border-radius: 13px;
    border: 1px solid #E0E8EF;
    padding: 15px;
}
.footer {
    text-align: center;
    color: #718096;
    font-size: 13px;
    padding: 20px 5px;
    border-top: 1px solid #DCE5ED;
    margin-top: 35px;
}
[data-testid="stSidebar"] [data-testid="stSelectbox"] label,
[data-testid="stSidebar"] [data-testid="stSelectbox"] div,
[data-testid="stSidebar"] [data-testid="stSelectbox"] input {
    color: #173451;
}
[data-testid="stSidebar"] [data-testid="stAlert"] {
    background-color: #E2EAF2;
    color: #173451;
    border: 1px solid #C5D3E0;
}

[data-testid="stSidebar"] [data-testid="stAlert"] p {
    color: #173451 !important;
}
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# GEMINI CONNECTION
# --------------------------------------------------

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "doc_bytes" not in st.session_state:
    st.session_state.doc_bytes = None

if "doc_name" not in st.session_state:
    st.session_state.doc_name = None

if "doc_mime" not in st.session_state:
    st.session_state.doc_mime = None

if "doc_text" not in st.session_state:
    st.session_state.doc_text = ""

if "doc_pages" not in st.session_state:
    st.session_state.doc_pages = None

if "language" not in st.session_state:
    st.session_state.language = "English"

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------


with st.sidebar:

    st.markdown("# 📄 DocuEase")
    st.caption("AI DOCUMENT ASSISTANT")

    st.divider()

    st.markdown("### 🌐 Choose Language")

    language = st.selectbox(
        "Select your language",
        ["English", "Tamil", "Hindi"],
        key="language"
    )

    st.divider()

    st.markdown("### Navigation")

    page = st.radio(
        "Go to",
        [
            "🏠 Home / Upload",
            "📖 Document Summary",
            "📌 Important Information",
            "✅ Action Checklist",
            "💬 Ask DocuEase",
            "⚠️ Risky Terms & Warnings"
        ],
        label_visibility="collapsed"
    )


    st.divider()

    if st.session_state.doc_name:
        st.success("Document ready")
        st.caption(st.session_state.doc_name)
    else:
        st.info("No document uploaded yet.")

    st.caption("Understand documents in your own language.")

# --------------------------------------------------
# COMMON HEADER
# --------------------------------------------------

st.markdown("""
<div class="hero">
    <h1>DocuEase</h1>
    <p style="font-size:21px;font-weight:600;">
        Understand documents in your own language.
    </p>
    <p>Upload. Understand. Take action.</p>
</div>
""", unsafe_allow_html=True)

# --------------------------------------------------
# HOME / UPLOAD PAGE
# --------------------------------------------------

if page == "🏠 Home / Upload":

    st.markdown(
        '<div class="section-title">Welcome to DocuEase</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">'
        'Your AI-powered assistant for understanding official documents.'
        '</div>',
        unsafe_allow_html=True
    )

    with st.container(border=True):

        st.subheader("📂 Upload Your Document")

        st.write(
            "Upload a PDF or image of an official document. "
            "DocuEase will help you understand its contents."
        )

        uploaded_file = st.file_uploader(
            "Choose your document",
            type=["pdf", "jpg", "jpeg", "png"],
            key="document_uploader"
        )

        if uploaded_file is not None:

            file_bytes = uploaded_file.getvalue()
            extension = uploaded_file.name.lower().split(".")[-1]

            if extension == "pdf":
                mime_type = "application/pdf"
            elif extension in ["jpg", "jpeg"]:
                mime_type = "image/jpeg"
            else:
                mime_type = "image/png"

            # Save document in session state
            st.session_state.doc_bytes = file_bytes
            st.session_state.doc_name = uploaded_file.name
            st.session_state.doc_mime = mime_type

            document_text = ""
            page_count = None

            if extension == "pdf":

                try:
                    reader = PdfReader(BytesIO(file_bytes))
                    page_count = len(reader.pages)

                    for pdf_page in reader.pages:
                        extracted = pdf_page.extract_text()

                        if extracted:
                            document_text += extracted + "\n"

                except Exception as e:
                    st.error(f"Could not read this PDF: {e}")
                    st.stop()

            st.session_state.doc_text = document_text
            st.session_state.doc_pages = page_count

            st.success("Document uploaded successfully!")

    if st.session_state.doc_name:

        st.success(f"Current document: {st.session_state.doc_name}")

        if st.session_state.doc_pages is not None:
            st.caption(
                f"Number of pages: {st.session_state.doc_pages}"
            )
        else:
            st.caption("Image document uploaded.")

        if st.session_state.doc_text.strip():
            with st.expander("View extracted document text"):
                st.text(st.session_state.doc_text[:30000])

        st.info(
            "Your document is ready. Select any feature from "
            "the sidebar to explore it."
        )

    st.markdown("### Explore DocuEase")

    feature_columns = st.columns(2)

    features = [
        ("📖", "Document Summary", "Understand the whole document."),
        ("📌", "Important Information", "Find dates, amounts and conditions."),
        ("✅", "Action Checklist", "Identify what you need to do."),
        ("💬", "Ask DocuEase", "Ask questions about your document."),
        ("⚠️", "Risky Terms & Warnings", "Find unclear or unusual conditions.")
    ]

    for index, feature in enumerate(features):
        with feature_columns[index % 2]:
            with st.container(border=True):
                st.markdown(f"### {feature[0]} {feature[1]}")
                st.caption(feature[2])

# --------------------------------------------------
# DOCUMENT CHECK
# --------------------------------------------------

elif st.session_state.doc_bytes is None:

    st.warning("Please upload a document first.")

    st.info(
        "Go to Home / Upload from the sidebar and upload "
        "your PDF, JPG or PNG document."
    )

# --------------------------------------------------
# PREPARE DOCUMENT FOR GEMINI
# --------------------------------------------------

else:

    document_part = types.Part.from_bytes(
        data=st.session_state.doc_bytes,
        mime_type=st.session_state.doc_mime
    )

    def ask_gemini(prompt):

        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=[prompt, document_part]
        )

        return response.text

    # --------------------------------------------------
    # DOCUMENT SUMMARY
    # --------------------------------------------------

    if page == "📖 Document Summary":

        st.markdown(
            '<div class="section-title">📖 Document Summary</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="section-description">'
            'Understand the purpose and meaning of your document '
            'in simple language.'
            '</div>',
            unsafe_allow_html=True
        )

        if st.button("Explain My Document"):

            prompt = f"""
            Read the attached official document carefully.

            Explain this document in simple {language}.

            Include:
            1. What is this document about?
            2. Why was it issued?
            3. What is its overall purpose?
            4. What should an ordinary reader understand?

            Use simple language and short sentences.
            Explain the document as a whole.
            Do not repeat every date and amount.
            Do not invent information.
            If information is missing, say:
            "The document doesn't say."
            """

            with st.spinner("Preparing your summary..."):
                try:
                    st.markdown(ask_gemini(prompt))
                except Exception as e:
                    st.error(f"Error: {e}")

    # --------------------------------------------------
    # IMPORTANT INFORMATION
    # --------------------------------------------------

    elif page == "📌 Important Information":

        st.markdown(
            '<div class="section-title">📌 Important Information</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="section-description">'
            'Find important dates, amounts, people, responsibilities '
            'and consequences.'
            '</div>',
            unsafe_allow_html=True
        )

        if st.button("Extract Important Information"):

            prompt = f"""
            Read the attached document and extract important facts
            in simple {language}.

            Organize under:
            1. Important Dates and Deadlines
            2. Money and Amounts
            3. People and Organizations
            4. Responsibilities and Conditions
            5. Consequences and Penalties
            6. Other Essential Details

            Include only information found in the document.
            Preserve exact dates and amounts.
            Do not invent information.
            Do not repeat the general summary or create action steps.
            Include short exact quotations from the original document.
            Keep quotations in their original language.

            If information is missing, say:
            "The document doesn't say."
            """

            with st.spinner("Finding important information..."):
                try:
                    st.markdown(ask_gemini(prompt))
                except Exception as e:
                    st.error(f"Error: {e}")

    # --------------------------------------------------
    # ACTION CHECKLIST
    # --------------------------------------------------

    elif page == "✅ Action Checklist":

        st.markdown(
            '<div class="section-title">✅ Things You Need To Do</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="section-description">'
            'Get a simple checklist of actions you need to take.'
            '</div>',
            unsafe_allow_html=True
        )

        if st.button("Create My Checklist"):

            prompt = f"""
            Read the attached document and identify the actual actions
            the reader must take.

            Explain them in simple {language}.

            Rules:
            - Include only actions clearly supported by the document.
            - Include deadlines or amounts when relevant.
            - Do not repeat general information.
            - Do not invent tasks.
            - If no actions are mentioned, say:
              "No specific actions are mentioned in the document."
            - Return each task on a separate line.
            - Do not use numbering or checkbox symbols.
            - Return only the tasks.
            """

            with st.spinner("Preparing your checklist..."):
                try:
                    result = ask_gemini(prompt)

                    if "No specific actions are mentioned" in result:
                        st.info(result)
                    else:
                        tasks = [
                            line.strip().lstrip("0123456789.-)•☐☑ ")
                            for line in result.splitlines()
                            if line.strip()
                        ]

                        for i, task in enumerate(tasks):
                            if task:
                                st.checkbox(
                                    task,
                                    key=f"task_{i}"
                                )

                except Exception as e:
                    st.error(f"Error: {e}")

    # --------------------------------------------------
    # ASK DOCUEASE
    # --------------------------------------------------

    elif page == "💬 Ask DocuEase":

        st.markdown(
            '<div class="section-title">💬 Ask Questions About Your Document</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="section-description">'
            'Ask questions and receive answers based only on '
            'your uploaded document.'
            '</div>',
            unsafe_allow_html=True
        )

        question = st.text_input(
            "Enter your question",
            placeholder="Example: What is the last date for payment?"
        )

        if st.button("Ask DocuEase"):

            if question.strip():

                prompt = f"""
                Answer the user's question using ONLY the attached document.

                Question: {question}

                Answer in simple {language}.

                Rules:
                - Never use outside knowledge.
                - Never guess or invent information.
                - If the answer is missing, say:
                  "The document doesn't say."
                - Include an exact supporting quotation.
                - Keep the quotation in its original language.
                - Explain the answer clearly.
                - Do not give an unsupported answer.
                """

                with st.spinner("Finding your answer..."):
                    try:
                        st.subheader("DocuEase Answer")
                        st.markdown(ask_gemini(prompt))
                    except Exception as e:
                        st.error(f"Error: {e}")

            else:
                st.warning("Please enter a question.")

    # --------------------------------------------------
    # RISKY TERMS AND WARNINGS
    # --------------------------------------------------

    elif page == "⚠️ Risky Terms & Warnings":

        st.markdown(
            '<div class="section-title">⚠️ Risky Terms & Warnings</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="section-description">'
            'Identify unclear conditions, penalties and terms '
            'that may deserve your attention.'
            '</div>',
            unsafe_allow_html=True
        )

        if st.button("Check for Risky Terms"):

            prompt = f"""
            You are DocuEase, an official document explanation assistant.

            Carefully examine the attached document for terms or
            conditions that may deserve the reader's attention.

            Explain your findings in simple {language}.

            Check for:
            1. Unusually high fees or penalties.
            2. Unclear or confusing conditions.
            3. One-sided responsibilities.
            4. Unexpected cancellation or refund conditions.
            5. Missing important information.
            6. Strict deadlines or consequences.
            7. Other unusual or potentially risky terms.

            For every finding, provide:
            - The exact quotation from the document.
            - Why it may deserve attention.
            - What the reader should clarify.

            IMPORTANT RULES:
            - Only identify issues supported by the document.
            - Do not automatically label a clause illegal or fraudulent.
            - Do not assume that every strict condition is risky.
            - Do not invent risks.
            - Explain uncertainty honestly.
            - If no clear concerns are found, say so.
            - Keep quotations in the original language.
            """

            with st.spinner("Checking the document for unusual terms..."):
                try:
                    st.subheader("Document Warnings")
                    st.markdown(ask_gemini(prompt))
                except Exception as e:
                    st.error(f"Error: {e}")

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown("""
<div class="footer">
    <strong>DocuEase</strong> · Understand documents in your own language.
    <br><br>
    AI-powered document assistance for everyone.
    <br>
    General explanations only — not legal, medical or financial advice.
    Consult a qualified professional for important decisions.
</div>
""", unsafe_allow_html=True)
