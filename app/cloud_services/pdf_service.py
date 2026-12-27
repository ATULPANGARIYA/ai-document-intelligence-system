import fitz


def extract_text_from_pdf(file_content: bytes):
    """
    Extract text from every page of a PDF using PDF bytes.
    No permanent local file storage is required.
    """

    if not file_content:
        raise ValueError("PDF file is empty.")

    document = fitz.open(
        stream=file_content,
        filetype="pdf"
    )

    try:

        extracted_pages = []

        for page_number, page in enumerate(document, start=1):

            text = page.get_text("text")

            extracted_pages.append({
                "page_number": page_number,
                "text": text.strip()
            })

        return extracted_pages

    finally:
        document.close()