# backend/pdf_reader.py
from PyPDF2 import PdfReader

def extract_text_from_pdf(path, max_pages=None):
    reader = PdfReader(path)
    n = len(reader.pages)
    pages = range(n) if max_pages is None else range(min(n, max_pages))
    texts = []
    for i in pages:
        try:
            texts.append(reader.pages[i].extract_text() or "")
        except:
            continue
    return "\n".join(texts)
