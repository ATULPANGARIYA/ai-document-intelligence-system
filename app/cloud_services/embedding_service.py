import os
import math

from dotenv import load_dotenv
from google import genai
from google.genai import types

from app.cloud_services.database_service import get_db_connection


load_dotenv()

# --------------------------------------------------
# GEMINI CONFIGURATION
# --------------------------------------------------

EMBEDDING_MODEL = "gemini-embedding-001"
EMBEDDING_DIMENSIONS = 768

_gemini_client = None


def get_gemini_client():

    global _gemini_client

    if _gemini_client is None:

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError("GEMINI_API_KEY is missing.")

        _gemini_client = genai.Client(api_key=api_key)

    return _gemini_client


# --------------------------------------------------
# TEXT CHUNKING
# --------------------------------------------------

def split_text_into_chunks(
    text: str,
    chunk_size: int = 500,
    overlap: int = 100
):

    words = text.split()

    chunks = []

    start = 0

    while start < len(words):

        end = start + chunk_size

        chunk = " ".join(words[start:end])

        if chunk.strip():
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


# --------------------------------------------------
# GENERATE EMBEDDINGS
# --------------------------------------------------

def generate_embeddings(texts, task_type):

    client = get_gemini_client()

    all_embeddings = []

    # Process maximum 50 texts per request
    for start in range(0, len(texts), 50):

        batch = texts[start:start + 50]

        response = client.models.embed_content(
            model=EMBEDDING_MODEL,
            contents=batch,
            config=types.EmbedContentConfig(
                task_type=task_type,
                output_dimensionality=EMBEDDING_DIMENSIONS
            )
        )

        for embedding in response.embeddings:

            values = list(embedding.values)

            # Normalize the vector
            magnitude = math.sqrt(
                sum(value * value for value in values)
            )

            if magnitude == 0:
                raise ValueError("Invalid embedding generated.")

            normalized = [
                value / magnitude
                for value in values
            ]

            all_embeddings.append(normalized)

    return all_embeddings


# --------------------------------------------------
# STORE DOCUMENT EMBEDDINGS
# --------------------------------------------------

def store_document_embeddings(file_id: str, pages: list):

    all_chunks = []

    for page in pages:

        page_number = page["page_number"]

        page_text = page["text"]

        chunks = split_text_into_chunks(page_text)

        for chunk_index, chunk in enumerate(chunks):

            all_chunks.append({
                "text": chunk,
                "page_number": page_number,
                "chunk_index": chunk_index
            })

    if not all_chunks:
        raise ValueError("No readable text found in PDF.")

    documents = [
        item["text"]
        for item in all_chunks
    ]

    embeddings = generate_embeddings(
        documents,
        "RETRIEVAL_DOCUMENT"
    )

    supabase = get_db_connection()

    records = []

    for index, item in enumerate(all_chunks):

        records.append({
            "file_id": file_id,
            "chunk_text": item["text"],
            "page_number": item["page_number"],
            "chunk_index": item["chunk_index"],
            "embedding": embeddings[index]
        })

    # Insert records in batches
    for start in range(0, len(records), 50):

        batch = records[start:start + 50]

        supabase.table("document_chunks").insert(
            batch
        ).execute()

    return {
        "total_chunks": len(all_chunks),
        "stored_embeddings": len(embeddings)
    }


# --------------------------------------------------
# SEARCH DOCUMENT
# --------------------------------------------------

def search_document(
    file_id: str,
    question: str,
    top_k: int = 3
):

    question_embedding = generate_embeddings(
        [question],
        "RETRIEVAL_QUERY"
    )[0]

    supabase = get_db_connection()

    response = supabase.rpc(
        "match_document_chunks",
        {
            "query_embedding": question_embedding,
            "match_file_id": file_id,
            "match_count": top_k
        }
    ).execute()

    return response.data or []


# --------------------------------------------------
# DELETE DOCUMENT EMBEDDINGS
# --------------------------------------------------

def delete_document_embeddings(file_id: str):

    supabase = get_db_connection()

    supabase.table("document_chunks").delete().eq(
        "file_id",
        file_id
    ).execute()

    return True