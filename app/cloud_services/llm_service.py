import os

from dotenv import load_dotenv
from google import genai
from google.genai import types


load_dotenv()


# --------------------------------------------------
# GEMINI CONFIGURATION
# --------------------------------------------------

MODEL_NAME = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.8-flash"
)

_gemini_client = None


def get_gemini_client():

    global _gemini_client

    if _gemini_client is None:

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY is missing."
            )

        _gemini_client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(
                timeout=120000
            )
        )

    return _gemini_client


# --------------------------------------------------
# GENERATE AI ANSWER
# --------------------------------------------------

def generate_answer(question: str, context: str):

    client = get_gemini_client()

    system_instruction = """
You are an intelligent document assistant.

Answer the user's question using ONLY the
information provided in the document context.

Rules:

1. Never invent information.
2. Do not use outside knowledge.
3. If the answer is unavailable in the context,
   clearly say that the document does not contain it.
4. Give clear and concise answers.
5. Maintain accuracy.
"""

    prompt = f"""
DOCUMENT CONTEXT:

{context}


USER QUESTION:

{question}


ANSWER:
"""

    try:

        print("Sending request to Gemini...")

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.2,
                max_output_tokens=1000
            )
        )

        print("Gemini response received.")

        if not response.text:
            raise ValueError(
                "Gemini returned an empty response."
            )

        return response.text.strip()

    except Exception as error:

        print("Gemini API Error:", str(error))

        raise RuntimeError(
            f"Gemini answer generation failed: {error}"
        ) from error