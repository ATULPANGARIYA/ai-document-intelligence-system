import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv()


def get_db_connection():

    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", 3306)),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    return connection


def save_document(
    file_id,
    filename,
    file_path,
    total_pages,
    total_characters,
    total_chunks
):

    connection = get_db_connection()
    cursor = connection.cursor()

    try:

        query = """
        INSERT INTO documents (
            file_id,
            filename,
            file_path,
            total_pages,
            total_characters,
            total_chunks
        )
        VALUES (%s, %s, %s, %s, %s, %s)
        """

        values = (
            file_id,
            filename,
            file_path,
            total_pages,
            total_characters,
            total_chunks
        )

        cursor.execute(query, values)
        connection.commit()

    finally:
        cursor.close()
        connection.close()


def save_chat_history(file_id, question, answer, source_pages):

    import json

    connection = get_db_connection()
    cursor = connection.cursor()

    try:

        query = """
        INSERT INTO chat_history (
            file_id,
            question,
            answer,
            source_pages
        )
        VALUES (%s, %s, %s, %s)
        """

        values = (
            file_id,
            question,
            answer,
            json.dumps(source_pages)
        )

        cursor.execute(query, values)
        connection.commit()

    finally:
        cursor.close()
        connection.close()


def get_chat_history(file_id):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:

        query = """
        SELECT *
        FROM chat_history
        WHERE file_id = %s
        ORDER BY created_at ASC
        """

        cursor.execute(query, (file_id,))

        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


def get_all_documents():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:

        cursor.execute("""
            SELECT *
            FROM documents
            ORDER BY created_at DESC
        """)

        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


def get_document(file_id):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:

        cursor.execute(
            "SELECT * FROM documents WHERE file_id = %s",
            (file_id,)
        )

        return cursor.fetchone()

    finally:
        cursor.close()
        connection.close()


def delete_document(file_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    try:

        connection.start_transaction()

        cursor.execute(
            "DELETE FROM chat_history WHERE file_id = %s",
            (file_id,)
        )

        cursor.execute(
            "DELETE FROM documents WHERE file_id = %s",
            (file_id,)
        )

        deleted = cursor.rowcount

        connection.commit()

        return deleted > 0

    except Exception:

        connection.rollback()
        raise

    finally:

        cursor.close()
        connection.close()