# 🩺 MediExplain AI

**MediExplain AI** is a fully local, free, and private AI-powered medical report explainer. It helps users understand complex medical jargon, blood test results, and prescriptions by translating them into plain English. 

Designed for privacy and ease of use, it runs entirely on your local machine—no data ever leaves your computer. No OpenAI keys, no subscriptions, and no cloud processing required.

## 🚀 Features

| Feature | Description |
| :--- | :--- |
| **📄 PDF Parsing** | Extracts text from digital medical reports using `pdfplumber`. |
| **🩸 OCR Support** | Uses `EasyOCR` to read text from photos of blood tests or prescriptions. |
| **🧠 Local LLM** | Powered by `Ollama` (default: llama3.2) for intelligent explanations. |
| **🔬 Lab Highlights** | Automatically detects and flags abnormal values (High/Low). |
| **💬 RAG Chat** | Ask follow-up questions about your report using a local Vector DB (`ChromaDB`). |
| **🔒 100% Private** | Runs locally on your machine. Your medical data stays with you. |

## 🛠️ Quick Start

### 1. Clone the repository
```bash
git clone <repository-url>
cd medical-explainer
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Setup Ollama
- Download and install Ollama from [ollama.com](https://ollama.com).
- Open your terminal and pull the default model:
  ```bash
  ollama pull llama3.2
  ```
- Ensure the Ollama server is running (usually automatic, or run `ollama serve`).

### 4. Run the App
```bash
streamlit run app.py
```

## 🏗️ Project Structure
```text
medical-explainer/
├── app.py            # Main Streamlit application
├── requirements.txt  # Python dependencies
└── README.md         # Setup and usage guide
```

## ⚙️ How It Works
```text
[ Upload File ] ───▶ [ Text Extraction ] ───▶ [ ChromaDB ]
      │                   (OCR/PDF)               (RAG Storage)
      │                       │                       │
      ▼                       ▼                       ▼
[ Image/PDF ]        [ Ollama (LLM) ] <───▶ [ Chat Interface ]
                              │
                              ▼
                [ Explanation & Highlights ]
```

## 🔄 Switching Models
You can use other models by pulling them via Ollama and selecting them in the sidebar:
- **Llama 3.2 (Default):** `ollama pull llama3.2`
- **Llama 3.1:** `ollama pull llama3.1`
- **Mistral:** `ollama pull mistral`
- **Gemma 2:** `ollama pull gemma2`

## ⚠️ Disclaimer
**MediExplain AI is for educational purposes only.** It is NOT a substitute for professional medical advice, diagnosis, or treatment. Always seek the advice of your physician or other qualified health provider with any questions you may have regarding a medical condition.

## ❓ Troubleshooting

| Problem | Solution |
| :--- | :--- |
| **Ollama connection refused** | Ensure `ollama serve` is running in the background. |
| **Model not found** | Run `ollama pull llama3.2` (or your chosen model). |
| **Garbled OCR results** | Ensure the photo is clear, well-lit, and high-resolution. |
| **PDF text not extracted** | If the PDF is a scanned image, try uploading it as an image file. |
| **ChromaDB errors** | Try running `pip install chromadb --upgrade`. |

## 📦 Dependencies
- `Streamlit`: Web interface
- `pdfplumber`: PDF text extraction
- `EasyOCR`: Image-to-text (OCR)
- `Ollama`: Local LLM interaction
- `ChromaDB`: Vector database for RAG
- `Pillow` & `Numpy`: Image processing
