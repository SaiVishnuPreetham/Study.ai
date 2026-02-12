# 🧠 Study.ai

**An AI-powered study assistant that helps you understand anything — from PDFs and lecture notes to YouTube videos, audio recordings, and websites.**

Study.ai is an open-source, Retrieval-Augmented Generation (RAG) application built with Streamlit. Upload your study materials, ask questions in a conversational chat interface, and even generate AI podcasts from your sources — all with inline, citation-backed responses.

---

## ✨ Features

### 📁 Multi-Source Ingestion
- **Documents** — Upload PDFs, plain text (`.txt`), and Markdown (`.md`) files.
- **Audio Files** — Transcribe MP3, WAV, M4A, OGG, and other audio formats with speaker diarization via AssemblyAI.
- **YouTube Videos** — Paste a YouTube URL to automatically download, transcribe, and index the video's audio content.
- **Websites** — Scrape and index web pages using Firecrawl.
- **Pasted Text** — Copy-paste raw text directly into the app.

### 💬 RAG-Powered Chat with Interactive Citations
- Ask natural-language questions grounded in your uploaded sources.
- Every response includes **numbered citation references** (`[1]`, `[2]`, …) that trace back to the exact source chunk.
- **Hover-to-preview tooltips** let you inspect the cited content inline without leaving the chat.

### 🎙️ Podcast Studio
- Generate a two-speaker, AI-scripted podcast discussion from any uploaded source.
- Choose from **Conversational**, **Interview**, **Debate**, or **Educational** styles.
- Select a target duration (5–20 minutes).
- Audio is synthesized locally using **Kokoro TTS** and can be downloaded as a WAV file.

### 🧠 Conversation Memory
- Powered by **Zep**, the app persists conversation context across turns so follow-up questions work naturally.
- Session management allows you to reset and start fresh at any time.

### 🗄️ Vector Search
- Documents are chunked, embedded with **FastEmbed** (`BAAI/bge-small-en-v1.5`), and stored in **Milvus Lite**.
- On Windows, the app automatically falls back to **ChromaDB** since Milvus Lite is not supported.

---

## 🏗️ Architecture

````text
┌──────────────────────────────────────────────────────────────┐
│                        Streamlit UI (app.py)                 │
│   ┌────────────┐  ┌────────────┐  ┌────────────────────┐    │
│   │ Add Sources │  │    Chat    │  │   Podcast Studio   │    │
│   └─────┬──────┘  └─────┬──────┘  └─────────┬──────────┘    │
└─────────┼───────────────┼────────────────────┼───────────────┘
          │               │                    │
          ▼               ▼                    ▼
┌─────────────────┐ ┌──────────────┐ ┌──────────────────────┐
│ Document        │ │ RAG          │ │ Podcast Script Gen   │
│ Processing      │ │ Generator    │ │ (Gemini) + TTS       │
│ (PyMuPDF)       │ │ (Gemini)     │ │ (Kokoro)             │
└────────┬────────┘ └──────┬───────┘ └──────────────────────┘
         │                 │
         ▼                 ▼
┌─────────────────┐ ┌──────────────┐
│ Embedding       │ │ Memory Layer │
│ Generator       │ │ (Zep Cloud)  │
│ (FastEmbed)     │ └──────────────┘
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Vector Database  │
│ Milvus Lite /    │
│ ChromaDB         │
└──────────────────┘
````

---

## 📂 Project Structure

```text
Study.ai/
├── app.py                          # Streamlit application entry point
├── requirements.txt                # Python dependencies
├── LICENSE                         # MIT License
├── .gitignore
├── src/
│   ├── document_processing/
│   │   └── doc_processor.py        # PDF, TXT, Markdown chunking
│   ├── embeddings/
│   │   └── embedding_generator.py  # FastEmbed vector generation
│   ├── vector_database/
│   │   └── milvus_vector_db.py     # Milvus Lite / ChromaDB abstraction
│   ├── generation/
│   │   └── rag.py                  # RAG pipeline with citation-aware prompts
│   ├── memory/
│   │   └── memory_layer.py         # Zep-based conversation memory
│   ├── audio_processing/
│   │   ├── audio_transcriber.py    # AssemblyAI audio transcription
│   │   └── youtube_transcriber.py  # YouTube download + transcription
│   ├── web_scraping/
│   │   └── web_scraper.py          # Firecrawl web page scraping
│   └── podcast/
│       ├── script_generator.py     # Gemini-powered podcast script creation
│       └── text_to_speech.py       # Kokoro TTS audio synthesis
└── tests/
    └── notebook_pipeline.py        # End-to-end pipeline integration test
```

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.10+**
- API keys for the following services:

| Service | Purpose | Required | Get a Key |
|---------|---------|----------|-----------|
| [Google Gemini](https://aistudio.google.com/apikey) | LLM generation (chat, podcasts) | ✅ Yes | [Link](https://aistudio.google.com/apikey) |
| [AssemblyAI](https://www.assemblyai.com/) | Audio & YouTube transcription | ✅ Yes | [Link](https://www.assemblyai.com/) |
| [Firecrawl](https://www.firecrawl.dev/) | Web page scraping | ✅ Yes | [Link](https://www.firecrawl.dev/) |
| [Zep](https://www.getzep.com/) | Conversation memory | ✅ Yes | [Link](https://www.getzep.com/) |

### Installation

1. **Clone the repository**

   ```bash
   git clone https://github.com/SaiVishnuPreetham/Study.ai.git
   cd Study.ai
   ```

2. **Create and activate a virtual environment**

   ```bash
   python -m venv env
   source env/bin/activate   # Linux / macOS
   env\Scripts\activate      # Windows
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **(Optional) Create a `.env` file** for environment-based key management:

   ```env
   GEMINI_API_KEY=your_gemini_api_key
   ASSEMBLYAI_API_KEY=your_assemblyai_api_key
   FIRECRAWL_API_KEY=your_firecrawl_api_key
   ZEP_API_KEY=your_zep_api_key
   ```

   > **Note:** API keys can also be entered directly in the sidebar of the Streamlit app at runtime.

### Running the App

```bash
streamlit run app.py
```

The app will open in your default browser at `http://localhost:8501`.

---

## 🧪 Running Tests

An integration test script is provided to verify the full pipeline end-to-end:

```bash
python tests/notebook_pipeline.py
```

Make sure at least `GEMINI_API_KEY` is set in your environment before running.

---

## 📖 Usage

1. **Enter API Keys** — Provide your keys in the sidebar (or via `.env`). A status indicator shows which keys are configured.
2. **Add Sources** — Switch to the **📁 Add Sources** tab and upload documents, paste URLs, add YouTube links, or paste raw text.
3. **Chat** — Switch to the **💬 Chat** tab and ask questions. Responses will include numbered citations; hover over them to preview the source content.
4. **Generate Podcasts** — Switch to the **🎙️ Studio** tab, select a source, pick a style and duration, then click **Generate Podcast**. Listen inline or download the audio.
5. **Reset** — Click the 🗑️ **Reset** button in the chat to clear history and start a new session.

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| **Frontend** | [Streamlit](https://streamlit.io/) |
| **LLM** | [Google Gemini 2.5 Flash](https://ai.google.dev/) |
| **Embeddings** | [FastEmbed](https://github.com/qdrant/fastembed) (`BAAI/bge-small-en-v1.5`) |
| **Vector Store** | [Milvus Lite](https://milvus.io/) / [ChromaDB](https://www.trychroma.com/) (Windows fallback) |
| **Audio Transcription** | [AssemblyAI](https://www.assemblyai.com/) |
| **YouTube Download** | [yt-dlp](https://github.com/yt-dlp/yt-dlp) |
| **Web Scraping** | [Firecrawl](https://www.firecrawl.dev/) |
| **Conversation Memory** | [Zep Cloud](https://www.getzep.com/) + [CrewAI](https://www.crewai.com/) |
| **Text-to-Speech** | [Kokoro TTS](https://github.com/hexgrad/kokoro) |
| **PDF Parsing** | [PyMuPDF](https://pymupdf.readthedocs.io/) |

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

© 2025 P. Sai Vishnu Preetham