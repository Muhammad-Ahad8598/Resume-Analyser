import io
import logging
from PyPDF2 import PdfReader
from .base import BaseParser

logger = logging.getLogger(__name__)

class PDFParser(BaseParser):
    """PDF file parser"""
    
    def parse(self, file_bytes: bytes) -> str:
        """Extract text from PDF with validation and memory efficiency."""
        try:
            self.validate_content(file_bytes)
            
            with io.BytesIO(file_bytes) as pdf_file:
                reader = PdfReader(pdf_file)
                text = []
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text.append(page_text)
                
                if not text:
                    raise ValueError("No text extracted from PDF")
                
                return "\n".join(text)
        except Exception as e:
            logger.error(f"PDF parsing failed. Error: {str(e)}")
            raise ValueError(f"Failed to parse PDF: {str(e)}")