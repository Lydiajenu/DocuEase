
import streamlit as st
from io import BytesIO
from pypdf import PdfReader
from google import genai
from google.genai import types

st.set_page_config(page_title="DocuEase", page_icon="📄")

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

st.title("📄 DocuEase")
st.subheader("Understand documents in your own language.")

language = st.selectbox("Choose your language", ["English", "Tamil", "Hindi"])

st.divider()
st.header("Upload Your Document")

uploaded_file = st.file_uploader(
    "Upload an official document (PDF, JPG or PNG)",
    type=["pdf", "jpg", "jpeg", "png"]
)

if uploaded_file is not None:

    file_bytes = uploaded_file.getvalue()
    file_extension = uploaded_file.name.lower().split(".")[-1]

    document_text = ""
    page_count = None

    # Prepare PDF or image for Gemini
    if file_extension == "pdf":
        mime_type = "application/pdf"

        try:
            reader = PdfReader(BytesIO(file_bytes))
            page_count = len(reader.pages)

            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    document_text += page_text + "\n"

        except Exception as e:
            st.error(f"Could not read this PDF: {e}")
            st.stop()

    elif file_extension in ["jpg", "jpeg"]:
        mime_type = "image/jpeg"

    else:
        mime_type = "image/png"

    document_part = types.Part.from_bytes(
        data=file_bytes,
        mime_type=mime_type
    )

    st.success("Document uploaded successfully!")

    if page_count is not None:
        st.write("Number of pages:", page_count)
    else:
        st.write("Image uploaded successfully!")

    if document_text.strip():
        with st.expander("View extracted document text"):
            st.text(document_text[:30000])

    # Common function to send the uploaded document to Gemini
    def ask_gemini(prompt):
        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=[prompt, document_part]
        )
        return response.text

    # FEATURE 1: DOCUMENT SUMMARY
    st.divider()
    st.header("📖 Document Summary")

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

    # FEATURE 2: IMPORTANT INFORMATION
    st.divider()
    st.header("📌 Important Information")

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

    # FEATURE 3: NEXT STEPS CHECKLIST
    st.divider()
    st.header("✅ Things You Need To Do")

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
                            st.checkbox(task, key=f"task_{i}")

            except Exception as e:
                st.error(f"Error: {e}")

    # FEATURE 4: ASK QUESTIONS
    st.divider()
    st.header("💬 Ask Questions About Your Document")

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

    # FEATURE 5: RISKY TERMS AND WARNINGS
    st.divider()
    st.header("⚠️ Risky Terms & Warnings")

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

st.divider()

st.caption(
    "DocuEase provides general document explanations, "
    "not legal, medical or financial advice. "
    "Consult a qualified professional for important decisions."
)
