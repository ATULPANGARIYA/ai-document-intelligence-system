# DocuMind – AI Powered Document Intelligence System

DocuMind is an AI-powered document intelligence application that allows users to upload PDF documents, ask questions in natural language, and receive intelligent answers based on the document's content.

## Features

- PDF document upload
- Automatic PDF text extraction
- Text chunking and embedding generation
- Semantic search using ChromaDB
- AI-powered question answering
- Local LLM integration using Ollama and Gemma
- Source page references
- Chat history storage
- Document management and deletion
- PDF preview inside the application
- Open PDF in a new browser tab

## Tech Stack

**Frontend**
- React.js
- Vite
- JavaScript
- CSS
- Lucide React

**Backend**
- Python
- FastAPI
- Uvicorn

**AI & Machine Learning**
- Sentence Transformers
- all-MiniLM-L6-v2
- Ollama
- Gemma

**Database & Storage**
- MySQL
- ChromaDB

**PDF Processing**
- PyMuPDF

## Project Architecture

React Frontend → FastAPI Backend → PDF Processing → Embeddings → ChromaDB Vector Search → Gemma LLM → AI Response

MySQL stores document information and chat history.

## Local Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd ai-document-intelligence-system
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file using `.env.example` as a reference.

Add your MySQL database credentials.

### 6. Start Ollama

Install Ollama and download the required model:

```bash
ollama pull gemma4:e2b
```

### 7. Start the backend

From the project root:

```bash
python -m uvicorn app.main:app --reload
```

Backend URL:

http://127.0.0.1:8000

API documentation:

http://127.0.0.1:8000/docs

### 8. Start the frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend URL:

http://localhost:5173

## Important Notes

- MySQL must be installed and configured locally.
- Ollama must be running with the required Gemma model.
- The embedding model is downloaded automatically when first required.
- Uploaded PDFs and vector database data are stored locally.
- Public deployment requires separately configuring hosted AI inference and database services.

## Project Status

Core application features implemented and locally tested.

## Author

Developed as an AI and Machine Learning portfolio project.