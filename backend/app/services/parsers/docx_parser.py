import io
import logging
from docx import Document
import docx2txt
from .base import BaseParser

logger = logging.getLogger(__name__)

class DOCXParser(BaseParser):
    """DOCX file parser"""
    
    def parse(self, file_bytes: bytes) -> str:
        """Robust DOCX parsing with multiple fallback methods."""
        try:
            self.validate_content(file_bytes)
            
            # First try with python-docx
            try:
                with io.BytesIO(file_bytes) as docx_file:
                    doc = Document(docx_file)
                    text_parts = []
                    
                    # Paragraphs
                    text_parts.extend(p.text for p in doc.paragraphs if p.text.strip())
                    
                    # Tables
                    for table in doc.tables:
                        for row in table.rows:
                            for cell in row.cells:
                                text_parts.extend(p.text for p in cell.paragraphs if p.text.strip())
                    
                    text = "\n".join(text_parts)
                    if text.strip():
                        return text
            except Exception:
                pass

            # Fallback to docx2txt if python-docx fails
            with io.BytesIO(file_bytes) as docx_file:
                text = docx2txt.process(docx_file)
                if text.strip():
                    return text

            raise ValueError("No text could be extracted from DOCX using any method")
        except Exception as e:
            logger.error(f"DOCX parsing failed. Error: {str(e)}")
            raise ValueError(f"Failed to parse DOCX: {str(e)}")