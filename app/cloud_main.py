import os
import json
import uuid
import time
import threading

from collections import defaultdict, deque

from dotenv import load_dotenv

from fastapi import (
    FastAPI,
    UploadFile,
    File,
    HTTPException,
    Depends,
    Request
)

from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response, JSONResponse

from pydantic import BaseModel, Field

from app.cloud_services.auth_service import get_current_user
from app.cloud_services.pdf_service import extract_text_from_pdf

from app.cloud_services.database_service import (
    get_db_connection,
    save_document,
    save_chat_history,
    get_chat_history,
    get_all_documents,
    get_document,
    delete_document
)

from app.cloud_services.storage_service import (
    upload_pdf_to_storage,
    download_pdf_from_storage,
    delete_pdf_from_storage
)

from app.cloud_services.embedding_service import (
    store_document_embeddings,
    search_document
)

from app.cloud_services.llm_service import generate_answer


load_dotenv()


# --------------------------------------------------
# FASTAPI APPLICATION
# --------------------------------------------------

app = FastAPI(
    title="DocuMind - AI Document Intelligence",
    description="AI-powered PDF document intelligence system.",
    version="2.3.0"
)


# --------------------------------------------------
# RATE LIMITING MIDDLEWARE
# --------------------------------------------------

RATE_LIMITS = {
    "/upload-pdf": (5, 3600),
    "/ask-question": (20, 60)
}

DEFAULT_LIMIT = (60, 60)

request_records = defaultdict(deque)
rate_limit_lock = threading.Lock()


@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):

    path = request.url.path

    # Skip public and documentation routes
    excluded_paths = {
        "/",
        "/health",
        "/docs",
        "/redoc",
        "/openapi.json",
        "/docs/oauth2-redirect"
    }

    if path in excluded_paths or request.method == "OPTIONS":
        return await call_next(request)

    # Select rate limit
    limit, window = RATE_LIMITS.get(
        path,
        DEFAULT_LIMIT
    )

    # Identify client IP
    client_ip = (
        request.client.host
        if request.client
        else "unknown"
    )

    key = f"{client_ip}:{path}"

    current_time = time.monotonic()

    with rate_limit_lock:

        records = request_records[key]

        # Remove expired requests
        while records and records[0] <= current_time - window:
            records.popleft()

        # Check request limit
        if len(records) >= limit:

            retry_after = max(
                1,
                int(window - (current_time - records[0]))
            )

            return JSONResponse(
                status_code=429,
                content={
                    "success": False,
                    "detail": "Too many requests. Please try again later."
                },
                headers={
                    "Retry-After": str(retry_after)
                }
            )

        # Record current request
        records.append(current_time)

    return await call_next(request)


# --------------------------------------------------
# CORS CONFIGURATION
# --------------------------------------------------

allowed_origins = os.getenv(
    "FRONTEND_ORIGINS",
    "http://localhost:5173"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip()
        for origin in allowed_origins.split(",")
        if origin.strip()
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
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
        "message": "DocuMind Cloud API is running."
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
# --------------------------------------------------
# UPLOAD PDF
# --------------------------------------------------

@app.post("/upload-pdf")
async def upload_pdf(
    request: Request,
    file: UploadFile = File(...),
    current_user=Depends(get_current_user)
):

    owner_id = str(current_user.id)

    if not file.filename or not file.filename.lower().endswith(".pdf"):

        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed."
        )

    # Maximum upload size: 20 MB
    MAX_FILE_SIZE = 20 * 1024 * 1024

    # Read file in small chunks to protect memory
    chunks = []
    total_size = 0

    try:

        while True:

            chunk = await file.read(1024 * 1024)

            if not chunk:
                break

            total_size += len(chunk)

            if total_size > MAX_FILE_SIZE:

                raise HTTPException(
                    status_code=413,
                    detail="File size cannot exceed 20 MB."
                )

            chunks.append(chunk)

    finally:

        await file.close()

    if total_size == 0:

        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty."
        )

    file_content = b"".join(chunks)

    if not file_content.startswith(b"%PDF-"):

        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file."
        )

    file_id = str(uuid.uuid4())

    storage_path = None
    document_saved = False

    try:

        pages = extract_text_from_pdf(file_content)

        if not pages:
            raise ValueError("No pages found in PDF.")

        total_pages = len(pages)

        total_characters = sum(
            len(page["text"])
            for page in pages
        )

        if total_characters == 0:
            raise ValueError(
                "No readable text found in PDF."
            )

        storage_path = upload_pdf_to_storage(
            file_id,
            file_content
        )

        save_document(
            file_id=file_id,
            filename=file.filename,
            file_path=storage_path,
            total_pages=total_pages,
            total_characters=total_characters,
            total_chunks=0,
            owner_id=owner_id
        )

        document_saved = True

        embedding_result = store_document_embeddings(
            file_id,
            pages
        )

        total_chunks = embedding_result["total_chunks"]

        get_db_connection().table("documents").update(
            {
                "total_chunks": total_chunks
            }
        ).eq(
            "file_id",
            file_id
        ).eq(
            "owner_id",
            owner_id
        ).execute()

        return {
            "success": True,
            "message": "PDF uploaded and processed successfully.",
            "file_id": file_id,
            "filename": file.filename,
            "total_pages": total_pages,
            "total_characters": total_characters,
            "total_chunks": total_chunks
        }

    except HTTPException:
        raise

    except Exception as error:

        if document_saved:

            try:
                delete_document(file_id, owner_id)
            except Exception:
                pass

        if storage_path:

            try:
                delete_pdf_from_storage(storage_path)
            except Exception:
                pass

        print("PDF upload error:", str(error))

        raise HTTPException(
            status_code=500,
            detail="PDF processing failed. Please try again."
        )


# --------------------------------------------------
# ASK QUESTION
# --------------------------------------------------

@app.post("/ask-question")
def ask_question(
    request: Request,
    question_request: QuestionRequest,
    current_user=Depends(get_current_user)
):

    owner_id = str(current_user.id)

    document = get_document(
        question_request.file_id,
        owner_id
    )

    if not document:

        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    try:

        matched_chunks = search_document(
            question_request.file_id,
            question_request.question,
            top_k=3
        )

        if not matched_chunks:

            raise HTTPException(
                status_code=404,
                detail="No relevant information found."
            )

        context_parts = []
        source_pages = []

        for chunk in matched_chunks:

            context_parts.append(
                f"Page {chunk['page_number']}: {chunk['chunk_text']}"
            )

            source_pages.append(
                chunk["page_number"]
            )

        context = "\n\n".join(context_parts)

        source_pages = sorted(set(source_pages))

        answer = generate_answer(
            question_request.question,
            context
        )

        save_chat_history(
            question_request.file_id,
            question_request.question,
            answer,
            source_pages
        )

        return {
            "success": True,
            "question": question_request.question,
            "answer": answer,
            "source_pages": source_pages,
            "retrieved_chunks": len(matched_chunks)
        }

    except HTTPException:
        raise

    except Exception as error:

        print("Question processing error:", str(error))

        raise HTTPException(
            status_code=500,
            detail="AI question processing failed."
        )


# --------------------------------------------------
# CHAT HISTORY
# --------------------------------------------------

@app.get("/chat-history/{file_id}")
def chat_history(
    file_id: str,
    current_user=Depends(get_current_user)
):

    owner_id = str(current_user.id)

    document = get_document(
        file_id,
        owner_id
    )

    if not document:

        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    history = get_chat_history(file_id)

    for item in history:

        if item.get("source_pages"):

            if isinstance(item["source_pages"], str):

                try:
                    item["source_pages"] = json.loads(
                        item["source_pages"]
                    )

                except json.JSONDecodeError:
                    item["source_pages"] = []

    return {
        "success": True,
        "file_id": file_id,
        "history": history
    }


# --------------------------------------------------
# GET ALL DOCUMENTS
# --------------------------------------------------

@app.get("/documents")
def documents(
    current_user=Depends(get_current_user)
):

    owner_id = str(current_user.id)

    all_documents = get_all_documents(owner_id)

    return {
        "success": True,
        "total_documents": len(all_documents),
        "documents": all_documents
    }


# --------------------------------------------------
# PDF PREVIEW
# --------------------------------------------------

@app.get("/documents/{file_id}/preview")
def preview_document(
    file_id: str,
    current_user=Depends(get_current_user)
):

    owner_id = str(current_user.id)

    document = get_document(
        file_id,
        owner_id
    )

    if not document:

        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    try:

        pdf_content = download_pdf_from_storage(
            document["file_path"]
        )

        return Response(
            content=pdf_content,
            media_type="application/pdf",
            headers={
                "Content-Disposition": "inline; filename=document.pdf",
                "Cache-Control": "private, no-store"
            }
        )

    except Exception as error:

        print("PDF preview error:", str(error))

        raise HTTPException(
            status_code=500,
            detail="Could not load PDF preview."
        )


# --------------------------------------------------
# GET SINGLE DOCUMENT DETAILS
# --------------------------------------------------

@app.get("/documents/{file_id}")
def document_details(
    file_id: str,
    current_user=Depends(get_current_user)
):

    owner_id = str(current_user.id)

    document = get_document(
        file_id,
        owner_id
    )

    if not document:

        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    return {
        "success": True,
        "document": document
    }


# --------------------------------------------------
# DELETE DOCUMENT
# --------------------------------------------------

@app.delete("/documents/{file_id}")
def remove_document(
    file_id: str,
    current_user=Depends(get_current_user)
):

    owner_id = str(current_user.id)

    document = get_document(
        file_id,
        owner_id
    )

    if not document:

        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    try:

        delete_pdf_from_storage(
            document["file_path"]
        )

        delete_document(
            file_id,
            owner_id
        )

        return {
            "success": True,
            "message": "Document and related data deleted successfully.",
            "file_id": file_id
        }

    except Exception as error:

        print("Document deletion error:", str(error))

        raise HTTPException(
            status_code=500,
            detail="Document deletion failed."
        )