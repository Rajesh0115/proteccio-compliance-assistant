# Sensitive Data Detection & Compliance Assistant

An AI-powered application that scans documents for sensitive/confidential information, classifies risk levels, and generates compliance recommendations.

Built as part of the **Proteccio Data — AI Research Innovation Internship** assignment.

## 🛠️ Setup Instructions

### 1. Clone the project
```bash
git clone https://github.com/Rajesh0115/proteccio-compliance-assistant.git
cd Proteccio_Project
```

### 2. Create a virtual environment (recommended)
```bash
python -m venv venv
venv\Scripts\activate       # Windows
# source venv/bin/activate  # macOS/Linux
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set up the API key
We use the free Groq API (Llama 3.3 70B model) for AI features.
Copy the example env file:
```bash
copy .env.example .env      # Windows
# cp .env.example .env      # macOS/Linux
```
Edit `.env` and replace `your_groq_api_key_here` with your actual key from [Groq Console](https://console.groq.com/keys).

### 5. Run the app
```bash
streamlit run app.py
```
The app will open in your browser at `http://localhost:8501`.

---

## 🏗️ Architecture Overview

The application follows a modular, multi-tier architecture built entirely in Python using Streamlit for the frontend. 

1. **Frontend Layer (`app.py`)**: A dynamic, glassmorphism-styled Streamlit interface. It handles user file uploads (PDF, CSV, TXT), displays data through tabs, and manages conversational state.
2. **Parsing Layer (`document_parser.py`)**: Uses `PyPDF2` and `pandas` to extract raw text seamlessly from different file formats.
3. **Detection Engine (`detector.py`)**: A pattern-matching engine utilizing pre-compiled regular expressions to quickly scan large text blocks for PII, financial data, and confidential keywords.
4. **Risk Classification (`risk_classifier.py`)**: Evaluates findings and applies business logic to score the document (0-100) and categorize it as Low, Medium, or High risk based on data severity.
5. **AI/LLM Engine (`ai_engine.py`)**: Interfaces with the Groq API (Llama-3.3-70b) to provide contextual compliance summaries and natural language document Q&A.

---

## 🧠 AI/ML Approach Used

The solution employs a **hybrid approach** combining deterministic pattern matching and Generative AI:

1. **Deterministic Detection (Regex)**: We intentionally chose regular expressions over ML-based Named Entity Recognition (NER) for the initial detection phase. Financial data (Credit Cards, IFSC) and national IDs (Aadhaar, PAN) follow strict mathematical formats. Regex ensures near 100% precision with low latency, avoiding the "hallucination" risks associated with LLM-based extraction.
2. **Generative AI (Groq + Llama 3.3 70B)**: The LLM is used strictly for **contextual analysis and natural language interactions**. Once the regex engine identifies sensitive data, we pass these findings along with the document context to the Llama model. The model generates human-readable compliance reports (e.g., citing DPDPA or PCI-DSS implications) and powers an interactive Q&A chatbot allowing users to ask questions about the document's contents.

---

## 🚧 Challenges Faced

1. **API Rate Limiting & Costs**: Initially, the project used Google Gemini, but we quickly ran into free-tier rate limits and quota exhaustion during testing. **Solution:** Migrated the entire AI engine to the Groq API (using Llama 3.3 70B), which offers much higher rate limits and faster inference speeds entirely for free.
2. **UI Limitations in Streamlit**: Achieving a highly polished, modern, "glassmorphism" aesthetic with animations is difficult in Streamlit due to its rigid component structure. **Solution:** Extensively utilized `st.markdown(unsafe_allow_html=True)` to inject global CSS overrides, completely transforming the default Streamlit look.
3. **Multi-format Parsing**: Handling unstructured PDFs versus structured CSVs required different approaches to ensure the detection engine received readable text. **Solution:** Standardized the output of the parsing module so that all files are flattened into a single searchable string before reaching the detection engine.

---

## 🚀 Future Improvements

1. **OCR Integration**: Currently, the parser only extracts text from digital PDFs. Integrating an OCR engine (like Tesseract or AWS Textract) would allow the system to scan scanned documents and images.
2. **Advanced NER Fallback**: Implementing an NLP library like spaCy to detect names, organizations, and unstructured addresses that regex cannot easily catch.
3. **Automated Redaction**: Allow users to download a "safe" version of their PDF where the detected sensitive information is automatically blacked out (redacted) in the file itself.
4. **Batch Processing**: Enable the uploading of zip files or entire directories to scan hundreds of documents simultaneously and generate an aggregated corporate risk report.
