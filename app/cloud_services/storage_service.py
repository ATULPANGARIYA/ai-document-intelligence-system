import os

from dotenv import load_dotenv
from supabase import create_client

load_dotenv()


# --------------------------------------------------
# SUPABASE STORAGE CONNECTION
# --------------------------------------------------

def get_storage_client():

    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_SECRET_KEY")

    if not supabase_url or not supabase_key:
        raise ValueError(
            "Supabase environment variables are missing."
        )

    return create_client(
        supabase_url,
        supabase_key
    )


# --------------------------------------------------
# UPLOAD PDF
# --------------------------------------------------

def upload_pdf_to_storage(file_id: str, file_content: bytes):

    supabase = get_storage_client()

    file_path = f"{file_id}.pdf"

    response = (
        supabase.storage
        .from_("documents")
        .upload(
            path=file_path,
            file=file_content,
            file_options={
                "content-type": "application/pdf",
                "upsert": "false"
            }
        )
    )

    return file_path


# --------------------------------------------------
# DOWNLOAD PDF
# --------------------------------------------------

def download_pdf_from_storage(file_path: str):

    supabase = get_storage_client()

    response = (
        supabase.storage
        .from_("documents")
        .download(file_path)
    )

    return response


# --------------------------------------------------
# DELETE PDF
# --------------------------------------------------

def delete_pdf_from_storage(file_path: str):

    supabase = get_storage_client()

    response = (
        supabase.storage
        .from_("documents")
        .remove([file_path])
    )

    return True