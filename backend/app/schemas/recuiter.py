# recuiter.py
from pydantic import BaseModel
from typing import List, Dict, Optional

class ContactInfo(BaseModel):
    name: Optional[str]
    email: Optional[str]
    phone: Optional[str]
    linkedin: Optional[str]

class SkillBreakdown(BaseModel):
    score: float
    max: float
    matched: List[str]
    missing: List[str]

class ExperienceBreakdown(BaseModel):
    score: float
    max: float
    years_required: Optional[int]
    years_detected: Optional[int]
    role_match: Optional[str]

class KeywordBreakdown(BaseModel):
    score: float
    max: float
    matched_keywords: int

class ScoringBreakdown(BaseModel):
    skills: SkillBreakdown
    experience: ExperienceBreakdown
    keywords: KeywordBreakdown

class ResumeResult(BaseModel):
    rank: int
    file_name: str
    overall_score: float
    scoring_breakdown: ScoringBreakdown
    extracted_contact_info: ContactInfo
    red_flags: List[str]
    ai_summary: str
