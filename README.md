
# 📄 DocuEase
### Understand documents in your own language.

DocuEase is an AI-powered application that helps people understand official documents in simple language.

Users can upload PDF documents or images and receive explanations in English, Tamil, or Hindi.

## ✨ Features

1. **Document Summary** – Understand the purpose and meaning of a document.
2. **Important Information** – Extract dates, deadlines, amounts, responsibilities and consequences.
3. **Action Checklist** – Identify the steps the reader needs to take.
4. **Ask Questions** – Ask questions and receive answers supported by the document.
5. **Risky Terms & Warnings** – Identify unclear conditions, penalties and terms that deserve attention.

## 🌐 Supported Languages
- English
- Tamil
- Hindi

## 🛠️ Technologies Used
- Python
- Streamlit
- Google Gemini AI
- PyPDF

## 🚀 Run Locally

Install the required packages:

```bash
pip install -r requirements.txt
```

Add your Gemini API key to `.streamlit/secrets.toml`:

```toml
GEMINI_API_KEY = "YOUR_API_KEY"
```

Run the application:

```bash
streamlit run app.py
```

## ⚠️ Disclaimer

DocuEase provides general document explanations and is not a substitute for professional legal, medical or financial advice.

## 🎯 Project Purpose

To make official documents easier to understand and more accessible to local communities through AI and multilingual explanations.
