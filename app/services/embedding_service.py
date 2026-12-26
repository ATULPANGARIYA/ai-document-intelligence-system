import chromadb
from sentence_transformers import SentenceTransformer


# Load local embedding model
embedding_model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)


# Initialize ChromaDB
chroma_client = chromadb.PersistentClient(
    path="./chroma_db"
)


# Create collection
collection = chroma_client.get_or_create_collection(
    name="document_embeddings",
    metadata={"hnsw:space": "cosine"}
)


def split_text_into_chunks(text: str, chunk_size: int = 500, overlap: int = 100):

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
        item["text"] for item in all_chunks
    ]

    embeddings = embedding_model.encode(
        documents,
        normalize_embeddings=True
    ).tolist()

    ids = [
        f"{file_id}_{index}"
        for index in range(len(all_chunks))
    ]

    metadatas = [
        {
            "file_id": file_id,
            "page_number": item["page_number"],
            "chunk_index": item["chunk_index"]
        }
        for item in all_chunks
    ]

    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )

    return {
        "total_chunks": len(all_chunks),
        "stored_embeddings": len(embeddings)
    }


def search_document(file_id: str, question: str, top_k: int = 3):

    question_embedding = embedding_model.encode(
        [question],
        normalize_embeddings=True
    ).tolist()

    results = collection.query(
        query_embeddings=question_embedding,
        n_results=top_k,
        where={"file_id": file_id}
    )

    matched_chunks = []

    if results["documents"]:

        for index, document in enumerate(results["documents"][0]):

            matched_chunks.append({
                "text": document,
                "page_number": results["metadatas"][0][index]["page_number"],
                "similarity_distance": results["distances"][0][index]
            })

    return matched_chunks


def delete_document_embeddings(file_id: str):

    collection.delete(
        where={"file_id": file_id}
    )

    return True