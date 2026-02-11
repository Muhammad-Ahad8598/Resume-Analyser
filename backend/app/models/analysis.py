# analysis.py table definition
from typing import Dict, List, Optional, Union, Tuple
from dataclasses import dataclass
from sqlalchemy import Column, Integer, Float, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import JSONB
from .database import Base

class ResumeAnalysis(Base):
    __tablename__ = "resume_analysis"

    id = Column(Integer, primary_key=True, index=True)
    score = Column(Float, nullable=False)
    keywords = Column(JSONB, nullable=False)
    ats_score = Column(Integer, nullable=False)
    structure_feedback = Column(JSONB, nullable=False)
    formatting = Column(JSONB, nullable=False)
    optimized_text = Column(Text, nullable=True)

    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)

    owner = relationship("User", back_populates="analyses")

    def __repr__(self):
        return f"<ResumeAnalysis(id={self.id}, owner_id={self.owner_id})>"



# @dataclass
# class ContactInfo:
#     email: Optional[str]
#     phone: Optional[str]
#     linkedin: Optional[str] = None
#     portfolio: Optional[str] = None

# @dataclass
# class KeywordAnalysis:
#     resume_keywords: List[str]
#     matched_keywords: List[str]
#     missing_keywords: List[str]
#     ats_match_score: Optional[str] = None

# @dataclass
# class ATSCompliance:
#     status: str
#     issues: List[str]
#     score: float
#     readability: Optional[float] = None
#     verdict: Optional[str] = None
#     medal: Optional[str] = None
#     buzzword_summary: Optional[Union[Dict, str]] = None

# @dataclass
# class Formatting:
#     status: str
#     suggestion: str
#     formatting_issues: Optional[List[str]] = None

# @dataclass
# class ExtractedEntities:
#     skills: List[Tuple[str, float]]
#     experience: List[str]
#     education: List[str]
#     certifications: List[str]
#     projects: List[str]
#     ats_readiness_score: str

# @dataclass
# class SkillGap:
#     matched_skills: List[str]
#     missing_skills: List[str]

# @dataclass
# class SectionScores:
#     skills: float
#     experience: float
#     education: float
#     formatting: float
#     ats_compliance: float
#     certifications: float
#     projects: float
#     overall: float

# @dataclass
# class AnalysisResult:
#     score: float
#     keywords: 'KeywordAnalysis'
#     structure: List[str]
#     ats: 'ATSCompliance'
#     formatting: 'Formatting'
#     entities: 'ExtractedEntities'
#     skill_gap: 'SkillGap'
#     suggestions: List[str]
#     contact_info: Optional['ContactInfo'] = None
#     score_breakdown: Optional['SectionScores'] = None
#     optimization_suggestions: Optional[List[str]] = None
#     optimized_text: Optional[str] = None
#     warnings: Optional[List[str]] = None
#     font_check: Optional[str] = None   # 👈 added field









#     from dataclasses import dataclass
# from typing import Dict, List, Optional, Union, Any

# @dataclass
# class AnalysisResult:
#     score: float
#     keywords: Dict[str, List[str]]
#     structure_feedback: List[str]
#     ats_compliance: Dict[str, Union[str, List[str]]]
#     formatting: Dict[str, str]
#     optimized_text: Optional[str] = None