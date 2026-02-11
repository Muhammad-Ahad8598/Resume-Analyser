"""
utils.py
Industry-standard constants, regex patterns, and helper utilities used
across the real-time ATS resume analysis pipeline.
"""

import re
from typing import FrozenSet, Pattern, Dict


# =========================
# FILE & SYSTEM CONSTANTS
# =========================

PDF_MAGIC_NUMBER = b"%PDF"
DOCX_MAGIC_NUMBER = b"PK"

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB
MIN_WORD_COUNT = 30
MAX_KEYWORDS = 15

DEFAULT_MAX_WORKERS = 4
LRU_CACHE_SIZE = 256


# =========================
# FILE TYPE DETECTION
# =========================

def detect_file_type(data: bytes) -> str:
    """Detect whether the uploaded file is PDF or DOCX."""
    if data.startswith(PDF_MAGIC_NUMBER):
        return "pdf"
    if data.startswith(DOCX_MAGIC_NUMBER):
        return "docx"
    return "unknown"


# =========================
# WORD & TOKEN PATTERNS
# =========================

WORD_PATTERN: Pattern = re.compile(
    r"\b[^\W\d_]{3,}\b",
    re.UNICODE
)

STOPWORDS: FrozenSet[str] = frozenset({
    # English stopwords
    "a", "an", "the", "and", "or", "but", "is", "are", "was", "were",
    "of", "in", "on", "at", "by", "with", "to", "from", "for", "that",
    "this", "it", "as", "be", "been", "being", "which", "about", "into",
    "over", "under", "so", "than", "too", "very",

    # Resume filler words
    "responsible", "duties", "experience", "experienced", "skills",
    "knowledge", "ability", "capable", "proficient", "worked", "working",
    "involved", "participated", "assisted", "helped", "tasked", "handling",
    "various", "multiple", "several",

    # Soft skills fluff
    "team", "teams", "member", "members", "client", "clients",
    "company", "organization", "project", "projects",

    # Overused adjectives
    "strong", "excellent", "good", "great", "effective",
    "successful", "hardworking", "dedicated", "motivated",
    "driven", "passionate", "dynamic", "creative",
})


# =========================
# CONTACT DETAILS EXTRACTION
# =========================

EMAIL_PATTERN: Pattern = re.compile(
    r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
)

PHONE_PATTERN: Pattern = re.compile(
    r"(\+?\d{1,3}[-.\s]?)?\(?\d{2,4}\)?[-.\s]?\d{3,5}[-.\s]?\d{4}",
    re.I
)

URL_PATTERN: Pattern = re.compile(
    r"https?://\S+|www\.\S+",
    re.I
)


# =========================
# DATES (VERY IMPORTANT FOR ATS)
# =========================

DATE_PATTERN: Pattern = re.compile(
    r"\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)"
    r"[a-z]*\.?\s+\d{4}\b|\b\d{4}\b",
    re.I
)


# =========================
# HEADINGS & SECTIONS
# =========================

SECTION_KEYWORDS = [
    "experience", "work experience", "employment",
    "education", "summary", "profile", "objective",
    "skills", "technical skills", "projects",
    "certifications", "achievements", "publications",
    "work history"
]

# SECTION_PATTERNS: Pattern = re.compile(
#     r"(?:\n\s*)(" + "|".join(SECTION_KEYWORDS) + r")",
#     re.I
# )


SECTION_PATTERNS: Pattern = re.compile(
    r"^\s*(" + "|".join(SECTION_KEYWORDS) + r")",
    re.I | re.M
)



HEADING_PATTERNS = (
    re.compile(r"\bEducation\b", re.I),
    re.compile(r"\bExperience\b", re.I),
    re.compile(r"\bSkills?\b", re.I),
    re.compile(r"\bProjects?\b", re.I),
    re.compile(r"\bCertifications?\b", re.I),
)


# =========================
# EDUCATION DEGREE DETECTION
# =========================

EDUCATION_DEGREES = [
    r"\bB\.?Sc\b", r"\bM\.?Sc\b", r"\bB\.?Tech\b", r"\bM\.?Tech\b",
    r"\bBachelor'?s\b", r"\bMaster'?s\b",
    r"BS\b", r"MS\b", r"MBA\b", r"BE\b", r"ME\b",
]

DEGREE_PATTERN = re.compile(
    "(" + "|".join(EDUCATION_DEGREES) + ")",
    re.I
)


# =========================
# BULLET PATTERNS (MS WORD / PDF)
# =========================

BULLET_PATTERNS = (
    
    re.compile(r"(?:\n?\s*)?[•\-*→›➤▪]\s+.+"),
    re.compile(r"(?:\n\s*)?\d+\.\s+\w+"),          # 1. 2. 3.
    re.compile(r"(?:\n\s*)?[a-z]\)\s+\w+", re.I),  # a) b) c)
)


# =========================
# ATS-UNFRIENDLY PATTERNS
# =========================

ATS_UNFRIENDLY_PATTERNS: Dict[str, Pattern] = {
    "tables": re.compile(r"<table|columns?|grid", re.I),
    "images": re.compile(r"<img|picture|image|\.png|\.jpg|\.jpeg", re.I),
    "text_boxes": re.compile(r"text-box|shape|graphic|draw", re.I),
    "icons": re.compile(r"icon|svg|glyph|emoji", re.I),
}


# =========================
# FONT CHECK (ATS SAFE)
# =========================

STANDARD_FONTS: FrozenSet[str] = frozenset({
    "arial", "calibri", "helvetica", "times new roman",
    "verdana", "georgia"
})

