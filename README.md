# 🔬 ResearchIQ — AI-Powered Research Paper Assistant

> Long research papers take time to read. ResearchIQ answers your questions from them — by **meaning**, not just keywords.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)](https://python.org)
[![DSPy](https://img.shields.io/badge/DSPy-2.4%2B-orange)](https://dspy-docs.vercel.app/)
[![Gemini](https://img.shields.io/badge/Google%20Gemini-1.5%20Flash-blueviolet?logo=google)](https://ai.google.dev/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## 💡 How It Works

```
PDF  ──► Text Extraction (PyPDF)
          │
          ▼
     Text Chunking (sliding window / paragraph)
          │
          ▼
     Dense Embeddings (Sentence Transformers)
          │
          ▼
     FAISS Vector Index
          │
    ┌─────┴──────┐
    │  User asks │
    └─────┬──────┘
          ▼
     Semantic Search  ──► Top-K Passages
          │
          ▼
     DSPy ChainOfThought + Gemini  ──► Grounded Answer
```

| Step | Technology |
|------|------------|
| PDF Parsing | [PyPDF](https://pypdf.readthedocs.io/) |
| Text Chunking | Custom sliding-window + paragraph splitter |
| Embeddings | [Sentence Transformers](https://www.sbert.net/) (`all-MiniLM-L6-v2`) |
| Vector Search | [FAISS](https://github.com/facebookresearch/faiss) (`IndexFlatIP`) |
| LLM Pipeline | [DSPy](https://dspy-docs.vercel.app/) `ChainOfThought` |
| LLM Backend | [Google Gemini 1.5 Flash](https://ai.google.dev/) |

---

## 🗂️ Project Structure

```
ResearchIQ/
├── src/
│   ├── pdf_processor.py   # PDF text extraction & metadata
│   ├── chunker.py         # Text chunking strategies
│   ├── embedder.py        # Sentence Transformer embeddings + FAISS
│   ├── qa_pipeline.py     # DSPy + Gemini QA & summarization modules
│   └── researchiq.py      # Main entry-point & CLI
├── notebooks/
│   └── ResearchIQ.ipynb   # Interactive walkthrough (Colab-ready)
├── sample_papers/         # Drop your PDFs here
├── requirements.txt
└── README.md
```

---

## 🚀 Quick Start

### 1. Clone & Install
```bash
git clone https://github.com/nandini40/ResearchIQ.git
cd ResearchIQ
pip install -r requirements.txt
```

### 2. Set Your Gemini API Key
Get a free key at [Google AI Studio](https://aistudio.google.com/).
```bash
# Linux / macOS
export GEMINI_API_KEY="your_key_here"

# Windows (PowerShell)
$env:GEMINI_API_KEY = "your_key_here"
```

### 3. Run the CLI
```bash
cd src
python researchiq.py ../sample_papers/your_paper.pdf
```

### 4. Or Open the Notebook
Open `notebooks/ResearchIQ.ipynb` in **Google Colab** or locally with Jupyter:
```bash
jupyter notebook notebooks/ResearchIQ.ipynb
```

---

## 🐍 Python API

```python
from src.researchiq import ResearchIQ

riq = ResearchIQ(gemini_api_key="YOUR_KEY")
riq.load_paper("paper.pdf")

# Ask anything
result = riq.ask("What is the main contribution of this paper?")
print(result["answer"])
print(result["source_hint"])

# Summarize
summary = riq.summarize()
print(summary)
```

---

## 🧠 Key Design Decisions

- **Semantic Search over Keyword Search** — Sentence Transformer embeddings find relevant passages even when exact words don't match.
- **DSPy for structured LLM pipelines** — `ChainOfThought` signatures produce grounded, verifiable answers instead of hallucinations.
- **Overlapping chunks** — 10% word overlap between chunks prevents important content from falling on chunk boundaries.
- **L2-normalised embeddings** — Enables cosine similarity via FAISS's fast inner-product search (`IndexFlatIP`).

---

## 📚 Tech Stack

`Python` · `Google Gemini` · `DSPy` · `Sentence Transformers` · `FAISS` · `PyPDF` · `NumPy`

---

## 🛣️ Roadmap

- [ ] Gradio / Streamlit web UI
- [ ] Multi-document reasoning
- [ ] Citation-aware summarization
- [ ] Fine-tuned DSPy optimizers (MIPROv2)
- [ ] Export answers to PDF / Markdown

---

## 📄 License

MIT License — see [LICENSE](LICENSE).

---

> **Takeaway:** AI Engineering is not just prompts. It's building and connecting complete workflows. 🚀
