import pymupdf as fitz  # PyMuPDF

def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    """Reads raw bytes of an uploaded PDF and extracts clean text."""
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    text = ""
    for page in doc:
        text += page.get_text()
        
    # Remove extra whitespace and line breaks
    cleaned_text = " ".join(text.split())
    return cleaned_text