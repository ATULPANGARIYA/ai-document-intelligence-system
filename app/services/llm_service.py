import ollama


MODEL_NAME = "gemma4:e2b"


def generate_answer(question: str, context: str):

    prompt = f"""
You are an intelligent document assistant.

Answer the user's question using ONLY the information
provided in the document context.

Rules:
1. Do not invent information.
2. If the answer is not available in the context,
   clearly say that the document does not contain the answer.
3. Give a clear and concise answer.
4. Do not use outside knowledge.

DOCUMENT CONTEXT:
{context}

USER QUESTION:
{question}

ANSWER:
"""

    response = ollama.chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        options={
            "temperature": 0.2
        }
    )

    return response["message"]["content"].strip()