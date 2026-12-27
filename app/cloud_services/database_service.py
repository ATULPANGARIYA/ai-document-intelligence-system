import os
import json

from dotenv import load_dotenv
from supabase import create_client, Client


load_dotenv()

_supabase_client = None


def get_db_connection() -> Client:
    global _supabase_client

    if _supabase_client is None:

        supabase_url = os.getenv("SUPABASE_URL")
        supabase_key = os.getenv("SUPABASE_SECRET_KEY")

        if not supabase_url or not supabase_key:
            raise ValueError(
                "Supabase environment variables are missing."
            )

        _supabase_client = create_client(
            supabase_url,
            supabase_key
        )

    return _supabase_client


def save_document(
    file_id,
    filename,
    file_path,
    total_pages,
    total_characters,
    total_chunks,
    owner_id
):
    supabase = get_db_connection()

    data = {
        "file_id": file_id,
        "filename": filename,
        "file_path": file_path,
        "total_pages": total_pages,
        "total_characters": total_characters,
        "total_chunks": total_chunks,
        "owner_id": owner_id
    }

    response = supabase.table("documents").insert(
        data
    ).execute()

    return response.data


def save_chat_history(
    file_id,
    question,
    answer,
    source_pages
):
    supabase = get_db_connection()

    data = {
        "file_id": file_id,
        "question": question,
        "answer": answer,
        "source_pages": json.dumps(source_pages)
    }

    response = supabase.table("chat_history").insert(
        data
    ).execute()

    return response.data


def get_chat_history(file_id):

    supabase = get_db_connection()

    response = supabase.table(
        "chat_history"
    ).select(
        "*"
    ).eq(
        "file_id",
        file_id
    ).order(
        "created_at"
    ).execute()

    return response.data or []


def get_all_documents(owner_id):

    supabase = get_db_connection()

    response = supabase.table(
        "documents"
    ).select(
        "*"
    ).eq(
        "owner_id",
        owner_id
    ).order(
        "created_at",
        desc=True
    ).execute()

    return response.data or []


def get_document(file_id, owner_id):

    supabase = get_db_connection()

    response = supabase.table(
        "documents"
    ).select(
        "*"
    ).eq(
        "file_id",
        file_id
    ).eq(
        "owner_id",
        owner_id
    ).limit(1).execute()

    documents = response.data or []

    if not documents:
        return None

    return documents[0]


def delete_document(file_id, owner_id):

    supabase = get_db_connection()

    response = supabase.table(
        "documents"
    ).delete().eq(
        "file_id",
        file_id
    ).eq(
        "owner_id",
        owner_id
    ).execute()

    return len(response.data or []) > 0