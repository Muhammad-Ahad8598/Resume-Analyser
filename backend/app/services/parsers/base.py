import io
import logging
from abc import ABC, abstractmethod
from typing import Optional

logger = logging.getLogger(__name__)

class BaseParser(ABC):
    """Base class for all file parsers"""
    
    @abstractmethod
    def parse(self, file_bytes: bytes) -> str:
        """Parse file content and return text"""
        pass
    
    @staticmethod
    def validate_file_size(file_bytes: bytes, max_size: int) -> None:
        """Validate file size"""
        if len(file_bytes) > max_size:
            from ..utils import MAX_FILE_SIZE
            raise ValueError(f"File too large (max {MAX_FILE_SIZE/1024/1024}MB allowed)")
    
    @staticmethod
    def validate_content(file_bytes: bytes, min_size: int = 4) -> None:
        """Validate file has minimum content"""
        if len(file_bytes) < min_size:
            raise ValueError("File too small to be valid")