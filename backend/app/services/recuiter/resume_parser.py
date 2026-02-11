# resume_parser.py
import re
import pdfplumber
from docx import Document

async def parse_resume(file):
    content = await file.read()
    text = ""

    if file.filename.endswith(".pdf"):
        with pdfplumber.open(file.file) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ""
    elif file.filename.endswith(".docx"):
        doc = Document(file.file)
        for para in doc.paragraphs:
            text += para.text + " "

    contact_info = {
        "name": extract_name(text),
        "email": extract_email(text),
        "phone": extract_phone(text),
        "linkedin": extract_linkedin(text)
    }

    return text.lower(), contact_info

def extract_email(text):
    match = re.search(r'[\w\.-]+@[\w\.-]+', text)
    return match.group(0) if match else None

def extract_phone(text):
    match = re.search(r'\+?\d[\d\s\-]{8,}', text)
    return match.group(0) if match else None

def extract_linkedin(text):
    match = re.search(r'linkedin\.com/in/[a-zA-Z0-9\-_/]+', text)
    return match.group(0) if match else None

def extract_name(text):
    lines = text.split("\n")
    return lines[0][:40] if lines else None
