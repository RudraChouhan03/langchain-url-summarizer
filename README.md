# 🦜 LangChain: Summarize Text From YT or Website

A Streamlit web application that summarizes content from **YouTube videos** or **any website URL** using LangChain and the Groq LLM API.

---

## 📌 Features

- Summarizes any **YouTube video** using its auto-generated or manual transcript (supports all languages)
- Summarizes any **website/article** by extracting its text content
- Powered by **LLaMA 3.1** via Groq's ultra-fast inference API
- Clean, simple UI built with **Streamlit**
- Automatically detects the transcript language for YouTube videos

---

## 🖥️ Demo

> Enter a Groq API key in the sidebar → Paste a YouTube or website URL → Click **Summarize**

---

## 🗂️ Project Structure

```
langchain-url-summarizer-main/
│
├── app.py                  # Main Streamlit application
├── requirements.txt        # Python dependencies
└── README.md               # Project documentation
```

---

## ⚙️ Setup & Installation

### 1. Clone the repository

```bash
git clone https://github.com/RudraChouhan03/langchain-url-summarizer.git
cd "9-Text Summarization"
```

### 2. Create and activate a virtual environment

```bash
# Windows
python -m venv myvenv
myvenv\Scripts\activate

# macOS / Linux
python -m venv myvenv
source myvenv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the app

```bash
streamlit run app.py
```

---

## 🔑 Getting a Groq API Key

1. Go to [https://console.groq.com](https://console.groq.com)
2. Sign up or log in
3. Navigate to **API Keys** → click **Create API Key**
4. Copy the key and paste it into the app's sidebar

---

## 📦 Requirements

```
streamlit
langchain==0.1.20
langchain-community==0.0.38
langchain-groq==0.1.4
validators==0.28.1
youtube-transcript-api>=1.0.0
unstructured[html]
beautifulsoup4
lxml
requests
```

---

## 🚀 How It Works

```
User enters URL
      │
      ▼
Is it a YouTube URL?
   ├── YES → Extract video ID → Fetch transcript via youtube-transcript-api
   │          → Clean non-ASCII characters → Wrap in LangChain Document
   └── NO  → Load website content via UnstructuredURLLoader
                    │
                    ▼
         Send content to LLaMA 3.1 (via Groq)
         using LangChain summarization chain
                    │
                    ▼
         Display 300-word summary on screen
```

---

## 🛠️ Tech Stack

| Tool | Purpose |
|---|---|
| [Streamlit](https://streamlit.io) | Web UI framework |
| [LangChain](https://www.langchain.com) | LLM orchestration and summarization chain |
| [Groq](https://groq.com) | Ultra-fast LLM inference API |
| [LLaMA 3.1 8B](https://groq.com) | Language model for summarization |
| [youtube-transcript-api](https://github.com/jdepoix/youtube-transcript-api) | Fetches YouTube transcripts |
| [Unstructured](https://unstructured.io) | Extracts text from websites |
| [validators](https://validators.readthedocs.io) | URL validation |

---

## ⚠️ Known Limitations

- YouTube videos **without any transcript** (no captions at all) cannot be summarized
- Very long websites may exceed the LLM's context window with `chain_type="stuff"` — consider switching to `map_reduce` for large documents
- Groq API has **rate limits** on free tier usage

---

## 🐛 Common Errors & Fixes

| Error | Cause | Fix |
|---|---|---|
| `HTTP 400 Bad Request` | Outdated `pytube` library | Removed — now uses `youtube-transcript-api` instead |
| `NoTranscriptFound` | Video only has non-English transcript | Fixed — app now auto-detects any available language |
| `UnicodeEncodeError` | Emojis/special characters in transcript | Fixed — non-ASCII characters are stripped before sending to Groq |
| `AttributeError: no attribute 'get_transcript'` | `youtube-transcript-api` v1.0+ changed its API | Fixed — now uses `ytt_api.list()` and `.fetch()` |

---

## 👨‍💻 Author

### Rudra Chouhan

Computer Science Engineering Student  
Interested in Data Science, Generative AI, and Agentic AI

---

## 📄 License

This project is licensed under the MIT License.

---

## 🙌 Acknowledgements

- [LangChain Documentation](https://docs.langchain.com)
- [Groq API Documentation](https://console.groq.com/docs)
- [youtube-transcript-api](https://github.com/jdepoix/youtube-transcript-api)
