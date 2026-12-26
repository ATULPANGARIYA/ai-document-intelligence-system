import os
import uuid
import json

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from app.services.pdf_service import extract_text_from_pdf

from app.services.embedding_service import (
    store_document_embeddings,
    search_document,
    delete_document_embeddings
)

from app.services.llm_service import generate_answer

from app.database.db import (
    save_document,
    save_chat_history,
    get_chat_history,
    get_all_documents,
    get_document,
    delete_document
)


# --------------------------------------------------
# FASTAPI APPLICATION
# --------------------------------------------------

app = FastAPI(
    title="AI Powered Document Intelligence System",
    description="Upload PDFs and ask questions using AI.",
    version="1.0.0"
)


# --------------------------------------------------
# CORS CONFIGURATION
# --------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------------------------
# REQUEST MODEL
# --------------------------------------------------

class QuestionRequest(BaseModel):

    file_id: str

    question: str = Field(
        min_length=3,
        max_length=1000
    )


# --------------------------------------------------
# ROOT ROUTE
# --------------------------------------------------

@app.get("/")
def home():

    return {
        "success": True,
        "message": "AI Document Intelligence API is running."
    }


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.get("/health")
def health_check():

    return {
        "success": True,
        "status": "healthy"
    }


# --------------------------------------------------
# UPLOAD PDF
# --------------------------------------------------

@app.post("/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):

    if not file.filename.lower().endswith(".pdf"):

        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed."
        )

    file_content = await file.read()

    if not file_content:

        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty."
        )

    if len(file_content) > 20 * 1024 * 1024:

        raise HTTPException(
            status_code=400,
            detail="File size cannot exceed 20 MB."
        )

    if not file_content.startswith(b"%PDF-"):

        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file."
        )

    os.makedirs("uploads", exist_ok=True)

    file_id = str(uuid.uuid4())

    file_path = os.path.join(
        "uploads",
        f"{file_id}.pdf"
    )

    try:

        with open(file_path, "wb") as pdf_file:
            pdf_file.write(file_content)

        # Extract PDF text
        pages = extract_text_from_pdf(file_path)

        total_pages = len(pages)

        total_characters = sum(
            len(page["text"])
            for page in pages
        )

        # Store embeddings
        embedding_result = store_document_embeddings(
            file_id,
            pages
        )

        total_chunks = embedding_result["total_chunks"]

        # Save document metadata in MySQL
        save_document(
            file_id=file_id,
            filename=file.filename,
            file_path=file_path,
            total_pages=total_pages,
            total_characters=total_characters,
            total_chunks=total_chunks
        )

        return {
            "success": True,
            "message": "PDF uploaded and processed successfully.",
            "file_id": file_id,
            "filename": file.filename,
            "total_pages": total_pages,
            "total_characters": total_characters,
            "total_chunks": total_chunks
        }

    except Exception as error:

        # Clean up partially processed data
        try:
            delete_document_embeddings(file_id)
        except Exception:
            pass

        if os.path.exists(file_path):
            os.remove(file_path)

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# --------------------------------------------------
# ASK QUESTION
# --------------------------------------------------

@app.post("/ask-question")
def ask_question(request: QuestionRequest):

    document = get_document(request.file_id)

    if not document:

        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    # Search relevant document chunks
    matched_chunks = search_document(
        request.file_id,
        request.question,
        top_k=3
    )

    if not matched_chunks:

        raise HTTPException(
            status_code=404,
            detail="No relevant information found in the document."
        )

    # Prepare context for AI
    context_parts = []

    source_pages = []

    for chunk in matched_chunks:

        context_parts.append(
            f"Page {chunk['page_number']}: {chunk['text']}"
        )

        source_pages.append(
            chunk["page_number"]
        )

    context = "\n\n".join(context_parts)

    source_pages = sorted(set(source_pages))

    # Generate answer using local Gemma model
    answer = generate_answer(
        request.question,
        context
    )

    # Save conversation in MySQL
    save_chat_history(
        request.file_id,
        request.question,
        answer,
        source_pages
    )

    return {
        "success": True,
        "question": request.question,
        "answer": answer,
        "source_pages": source_pages,
        "retrieved_chunks": len(matched_chunks)
    }


# --------------------------------------------------
# CHAT HISTORY
# --------------------------------------------------

@app.get("/chat-history/{file_id}")
def chat_history(file_id: str):

    document = get_document(file_id)

    if not document:

        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    history = get_chat_history(file_id)

    for item in history:

        if item.get("source_pages"):

            if isinstance(item["source_pages"], str):
                item["source_pages"] = json.loads(
                    item["source_pages"]
                )

        if item.get("created_at"):

            item["created_at"] = (
                item["created_at"].isoformat()
            )

    return {
        "success": True,
        "file_id": file_id,
        "history": history
    }


# --------------------------------------------------
# GET ALL DOCUMENTS
# --------------------------------------------------

@app.get("/documents")
def documents():

    all_documents = get_all_documents()

    for document in all_documents:

        if document.get("created_at"):

            document["created_at"] = (
                document["created_at"].isoformat()
            )

    return {
        "success": True,
        "total_documents": len(all_documents),
        "documents": all_documents
    }


# --------------------------------------------------
# PDF PREVIEW
# --------------------------------------------------

@app.get("/documents/{file_id}/preview")
def preview_document(file_id: str):

    document = get_document(file_id)

    if not document:

        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    file_path = document["file_path"]

    if not os.path.exists(file_path):

        raise HTTPException(
            status_code=404,
            detail="PDF file not found."
        )

    return FileResponse(
        path=file_path,
        media_type="application/pdf",
        headers={
            "Content-Disposition": "inline"
        }
    )


# --------------------------------------------------
# GET SINGLE DOCUMENT DETAILS
# --------------------------------------------------

@app.get("/documents/{file_id}")
def document_details(file_id: str):

    document = get_document(file_id)

    if not document:

        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    if document.get("created_at"):

        document["created_at"] = (
            document["created_at"].isoformat()
        )

    return {
        "success": True,
        "document": document
    }


# --------------------------------------------------
# DELETE DOCUMENT
# --------------------------------------------------

@app.delete("/documents/{file_id}")
def remove_document(file_id: str):

    document = get_document(file_id)

    if not document:

        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    file_path = document["file_path"]

    try:

        # Delete vector embeddings
        delete_document_embeddings(file_id)

        # Delete MySQL records
        delete_document(file_id)

        # Delete uploaded PDF
        if os.path.exists(file_path):
            os.remove(file_path)

        return {
            "success": True,
            "message": "Document and related data deleted successfully.",
            "file_id": file_id
        }

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )