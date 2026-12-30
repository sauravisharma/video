# VidyAI – AI Video Assistant

An AI-powered video and audio intelligence platform that transforms long-form videos and audio recordings into meaningful summaries, searchable transcripts, actionable insights, and interactive conversations.

VidyAI helps users understand lengthy content without having to watch or listen to everything.

## Features

### 1. Video and Audio Processing
- Process YouTube videos using a URL.
- Upload local audio and video files.
- Extract and process audio for transcription.

### 2. AI-Powered Transcription
- Convert audio into text using Whisper.
- Support for English and Hinglish transcription.
- Process long recordings through audio chunks.

### 3. Intelligent Summarization
- Generate concise summaries of processed content.
- Automatically generate titles.
- Extract important information from lengthy recordings.

### 4. AI Insights Extraction
- Identify important action items.
- Extract key decisions.
- Identify open questions from the content.

### 5. Retrieval-Augmented Generation (RAG)
- Build a searchable knowledge base from the transcript.
- Store and retrieve relevant transcript information using vector embeddings.
- Ask questions about the processed video.
- Generate context-aware answers based on the source content.

### 6. Interactive Streamlit Interface
- Dashboard for video and audio processing.
- Dedicated transcript and AI insights sections.
- Interactive chat interface.
- Downloadable transcript, summaries and chat history.

## System Architecture

```text
                 USER INPUT
                     |
          +----------+----------+
          |                     |
      YouTube URL          Local Upload
          |                     |
          +----------+----------+
                     |
              AUDIO EXTRACTION
                     |
              AUDIO PROCESSING
                     |
                WHISPER ASR
                     |
                 TRANSCRIPT
                     |
          +----------+----------+
          |          |          |
       Summary   AI Insights   RAG
          |          |          |
          |     Action Items   Vector
          |     Decisions      Database
          |     Questions        |
          |          |       Retrieval
          +----------+----------+
                     |
                STREAMLIT UI
                     |
             INTERACTIVE CHAT
```

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Frontend / UI | Streamlit |
| Speech Recognition | OpenAI Whisper |
| LLM Integration | Configured LLM provider |
| AI Orchestration | LangChain |
| RAG | Retrieval-Augmented Generation |
| Vector Database | ChromaDB |
| Embeddings | HuggingFace |
| Video Extraction | yt-dlp |
| Audio Processing | FFmpeg |
| Environment Management | python-dotenv |

## Project Structure

```text
VidyAI/
│
├── app.py
├── main.py
├── Requirements.txt
├── .env
├── .gitignore
│
├── core/
│   ├── extractor.py
│   ├── rag_engine.py
│   ├── summarizer.py
│   ├── transcriber.py
│   └── vector_store.py
│
├── utils/
│   └── audio_processor.py
│
├── downloads/
│
└── vector_db/
```

## Installation and Setup

### Prerequisites

- Python 3.10 or later
- FFmpeg
- Git
- An API key for the LLM provider configured in the project

### 1. Clone the Repository

```bash
git clone https://github.com/sauravisharma/video.git
cd video
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
python -m pip install --upgrade pip
pip install -r Requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the root directory.

Add the API key variable required by your configured LLM integration:

```env
# Add your configured LLM provider API key here
```

Do not commit API keys or the `.env` file to GitHub.

### 5. Run the Application

```bash
streamlit run app.py
```

Open the local Streamlit URL displayed in the terminal, usually:

```text
http://localhost:8501
```

## How to Use

1. Launch VidyAI.
2. Enter a YouTube video URL or upload a local audio/video file.
3. Select the transcription language.
4. Start processing.
5. View the generated transcript.
6. Explore the summary and AI-generated insights.
7. Open Chat with Video to ask questions about the processed content.
8. Download the outputs when needed.

## Key Concepts

**Speech-to-Text:** Converts spoken content into a readable transcript.

**Text Summarization:** Condenses lengthy content into its important points.

**Information Extraction:** Identifies action items, decisions and unanswered questions.

**Retrieval-Augmented Generation:** Retrieves relevant transcript information before generating answers, helping ground responses in the processed content.

## Future Improvements

- User authentication and personalised workspaces.
- Persistent storage of processed videos and chat sessions.
- Support for multiple video platforms.
- Speaker identification and diarization.
- Timestamp-based transcript navigation.
- Export insights to PDF and other formats.
- Cloud deployment and scalable processing.
- Improved transcription speed and processing progress indicators.

## Disclaimer

VidyAI is an AI-assisted content analysis project. Generated transcripts, summaries and insights may contain inaccuracies and should be reviewed when accuracy is critical.

## Author

**Sauravi Sharma**

GitHub: https://github.com/sauravisharma

---

*VidyAI – Turn hours of video into minutes of understanding.*
