from pydantic import BaseModel
from typing import List, Dict, Optional
from app.schemas.ats import ATSCompliance, FormattingCheck

class KeywordBlock(BaseModel):
    resume_keywords: List[str]
    matched_keywords: List[str]
    missing_keywords: List[str]

class AnalysisResult(BaseModel):
    score: float
    keywords: KeywordBlock
    structure: List[str]
    ats: ATSCompliance
    formatting: FormattingCheck
    optimized_text: Optional[str] = None
    contact_info: Optional[Dict[str, Optional[str]]] = None
    font_check: Optional[Dict[str, str]] = None
