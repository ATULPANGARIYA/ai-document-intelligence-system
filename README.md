# DocuMind – AI-Powered Document Intelligence System

**DocuMind** is an AI-powered document intelligence platform that allows users to upload PDF documents, ask questions in natural language, and receive intelligent, context-aware answers based on document content.

The application combines document processing, vector search, embeddings, and Large Language Models (LLMs) to make information extraction and document understanding easier.

🌐 **Live Demo:** https://documind-frontend-ruby.vercel.app/

---

## Key Features

- PDF document upload and processing
- Automatic text extraction from PDF files
- Text chunking and embedding generation
- Semantic search and vector-based retrieval
- AI-powered question answering using Google Gemini
- Context-aware responses based on uploaded documents
- Source page references
- Chat history management
- PDF preview inside the application
- Document deletion
- Anonymous user authentication
- User-specific document access
- Private cloud document storage
- Upload size validation (20 MB limit)
- API rate limiting
- Privacy disclosure for AI document processing

---

## Application Architecture

DocuMind supports two execution environments.

### 1. Cloud Architecture

The cloud version allows users to access the application through a web browser without installing Python, Node.js, MySQL, or Ollama locally.

**Architecture:**

React + Vite Frontend
↓
FastAPI Backend
↓
Supabase Authentication
↓
PDF Processing and Text Extraction
↓
Google Gemini Embeddings
↓
Supabase PostgreSQL + pgvector
↓
Semantic Retrieval
↓
Google Gemini LLM
↓
AI-Generated Answer

**Cloud Services:**

- Frontend Hosting: Vercel
- Backend Hosting: Render
- Authentication: Supabase Auth
- Database: Supabase PostgreSQL
- Vector Search: pgvector
- File Storage: Supabase Storage
- AI Model: Google Gemini

### 2. Local Architecture

The local version supports document processing and AI question answering using locally configured services.

React Frontend
↓
FastAPI Backend
↓
PDF Processing
↓
Sentence Transformers
↓
ChromaDB Vector Search
↓
Ollama + Gemma LLM
↓
AI Response

**Local Services:**

- MySQL
- ChromaDB
- Sentence Transformers
- Ollama
- Gemma

---

## Technology Stack

| Category | Technologies |
|---|---|
| Frontend | React.js, Vite, JavaScript, CSS |
| Backend | Python, FastAPI, Uvicorn |
| AI / LLM | Google Gemini, Ollama, Gemma |
| Embeddings | Google Gemini Embeddings, Sentence Transformers |
| Vector Database | Supabase pgvector, ChromaDB |
| Database | PostgreSQL, MySQL |
| Authentication | Supabase Auth |
| Cloud Storage | Supabase Storage |
| PDF Processing | PyMuPDF |
| Version Control | Git, GitHub |
| Deployment | Vercel, Render |

---

## Security and Privacy

DocuMind includes several security measures:

- Bearer-token authentication for protected API endpoints.
- User-specific document ownership checks.
- Private cloud storage for uploaded documents.
- API rate limiting to reduce excessive requests.
- PDF file type validation.
- Maximum upload size of 20 MB.
- Privacy notice explaining document storage and AI processing.

Relevant document content is sent to Google's Gemini API for AI-powered answer generation. Third-party data processing is subject to the provider's applicable terms and privacy policies.

---

## Live Deployment

| Component | Platform |
|---|---|
| Frontend | Vercel |
| Backend API | Render |
| Database | Supabase |
| File Storage | Supabase |

**Live Application:**

https://documind-frontend-ruby.vercel.app/

**Backend API:**

https://ai-document-intelligence-system-9djr.onrender.com/

**API Health Check:**

https://ai-document-intelligence-system-9djr.onrender.com/health

---

## Local Installation and Setup

### Prerequisites

Install the following tools:

- Python
- Node.js and npm
- MySQL
- Ollama

### 1. Clone the Repository

```bash
git clone https://github.com/ATULPANGARIYA/ai-document-intelligence-system.git

cd ai-document-intelligence-system
```

### 2. Create a Python Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate the Environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install Backend Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file using `.env.example` as a reference.

Configure the required local database credentials and application settings.

Never commit secret keys or credentials to GitHub.

### 6. Configure Ollama

Install Ollama and download the required model:

```bash
ollama pull gemma4:e2b
```

Make sure Ollama is running before starting the application.

### 7. Start the Backend

From the project root:

```bash
python -m uvicorn app.main:app --reload
```

Backend:

http://127.0.0.1:8000

API Documentation:

http://127.0.0.1:8000/docs

### 8. Start the Frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend:

http://localhost:5173

---

## Cloud Deployment Configuration

The cloud deployment uses separate configuration for the frontend and backend.

### Frontend Environment Variables

Configure these in Vercel:

```env
VITE_API_URL=your_backend_url
VITE_SUPABASE_URL=your_supabase_url
VITE_SUPABASE_ANON_KEY=your_supabase_publishable_or_anon_key
```

### Backend Environment Variables

Configure these in Render:

```env
SUPABASE_URL=your_supabase_url
SUPABASE_SECRET_KEY=your_supabase_secret_key
SUPABASE_ANON_KEY=your_supabase_anon_key
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
FRONTEND_ORIGINS=your_frontend_url
```

Use your own credentials and never expose secret keys publicly.

---

## Project Structure

```text
ai-document-intelligence-system/
│
├── app/
│   ├── cloud_services/
│   ├── cloud_main.py
│   └── main.py
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── PrivacyNotice.jsx
│   │   ├── PrivacyNotice.css
│   │   ├── authService.js
│   │   └── supabaseClient.js
│   └── package.json
│
├── requirements.txt
├── requirements-cloud.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## Future Enhancements

- Support for additional document formats.
- Multi-document question answering.
- Advanced document summarization.
- Improved retrieval and ranking strategies.
- Conversation export.
- Advanced document analytics.

---

## Project Status

**Status: Deployed and Operational**

The local application and cloud deployment have been implemented and tested.

---

## Author

**Atul Pangariya**

B.Tech – Artificial Intelligence and Machine Learning

GitHub: https://github.com/ATULPANGARIYA

---

*Built as an AI and Machine Learning portfolio project.*
