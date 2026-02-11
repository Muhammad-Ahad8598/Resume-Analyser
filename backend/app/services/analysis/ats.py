# ats.py
from __future__ import annotations
from typing import List, Optional, Dict, Pattern
import logging
import math
import re
from enum import Enum

# adjust this import if your package layout differs
from ..utils import (
    ATS_UNFRIENDLY_PATTERNS,
    STANDARD_FONTS,
    EMAIL_PATTERN,
    PHONE_PATTERN,
    DATE_PATTERN,
    SECTION_PATTERNS,
    WORD_PATTERN,
    STOPWORDS,
    BULLET_PATTERNS,
)

# Your ATSCompliance schema — adjust import path if needed
from app.schemas.ats import ATSCompliance

logger = logging.getLogger(__name__)


class ComplianceTier(Enum):
    EXCELLENT = "Excellent (ATS-ready)"
    GOOD = "Good (Minor fixes)"
    FAIR = "Fair (Needs improvement)"
    POOR = "Poor (Major problems)"


class ATSAnalysis:
    """
    Deterministic, industry-standard ATS analyzer.
    - No random fluctuations (deterministic outputs)
    - Clear, auditable scoring
    - Extensible: add more checks in _run_checks()
    """

    BASE_SCORE = 1000
    # weights / thresholds (easy to tune)
    PENALTY_WEIGHTS = {
        "ats_unfriendly": 250,
        "missing_contact": 300,
        "missing_sections": 120,
        "missing_dates": 80,
        "low_keyword_coverage": 220,
        "no_bullets": 50,
        "font_warning": 30,
    }

    BONUS_WEIGHTS = {
        "has_email": 40,
        "has_phone": 60,
        "has_sections": 80,
        "has_dates": 40,
        "keyword_coverage": 300,  # scaled by coverage ratio
        "bullets": 40,
    }

    KEYWORD_COVERAGE_THRESHOLDS = {
        "good": 0.6,
        "fair": 0.35,
    }

    def __init__(self) -> None:
        pass

    async def analyze(
        self,
        text: str,
        job_description: Optional[str] = None,
        industry: Optional[str] = None,
    ) -> ATSCompliance:
        """
        Analyze resume text for ATS readiness and return ATSCompliance.
        Deterministic scoring based purely on text heuristics.
        """
        feedback: List[str] = []
        penalties: Dict[str, float] = {}
        bonuses: Dict[str, float] = {}

        try:
            plain_text = (text or "").strip()
            lower_text = plain_text.lower()

            # ---------- 1) ATS-unfriendly structures ----------
            if any(p.search(lower_text) for p in ATS_UNFRIENDLY_PATTERNS.values()):
                penalties["ats_unfriendly"] = self.PENALTY_WEIGHTS["ats_unfriendly"]
                feedback.append("⛔ ATS-unfriendly structures found (tables, images, shapes, icons). Use plain text layout or simple single-column PDF/DOCX.")

            # ---------- 2) Contact info ----------
            has_email = bool(EMAIL_PATTERN.search(lower_text))
            has_phone = bool(PHONE_PATTERN.search(lower_text))
            if has_email:
                bonuses["has_email"] = self.BONUS_WEIGHTS["has_email"]
            if has_phone:
                bonuses["has_phone"] = self.BONUS_WEIGHTS["has_phone"]

            if not (has_email or has_phone):
                penalties["missing_contact"] = self.PENALTY_WEIGHTS["missing_contact"]
                feedback.append("📭 Missing contact information: include an email and phone number near top of resume.")

            # ---------- 3) Section headings ----------
            sections_found = len(list(SECTION_PATTERNS.finditer(lower_text)))
            if sections_found >= 2:
                bonuses["has_sections"] = self.BONUS_WEIGHTS["has_sections"]
            else:
                penalties["missing_sections"] = self.PENALTY_WEIGHTS["missing_sections"]
                feedback.append("🏷️ Minimal section structure detected — include clear 'Experience', 'Education', and 'Skills' headings.")

            # ---------- 4) Date presence (timelines) ----------
            has_date = bool(DATE_PATTERN.search(lower_text))
            if has_date:
                bonuses["has_dates"] = self.BONUS_WEIGHTS["has_dates"]
            else:
                penalties["missing_dates"] = self.PENALTY_WEIGHTS["missing_dates"]
                feedback.append("🗓️ No dates detected. ATS needs dates to understand job timeline (YYYY or 'Jan 2020').")

            # ---------- 5) Bullet usage ----------
            bullets_found = any(bp.search(lower_text) for bp in BULLET_PATTERNS)
            if bullets_found:
                bonuses["bullets"] = self.BONUS_WEIGHTS["bullets"]
            else:
                penalties["no_bullets"] = self.PENALTY_WEIGHTS["no_bullets"]
                feedback.append("• Use simple bullet points for responsibilities/results (avoid embedded images or fancy shapes).")

            # ---------- 6) Font/markup warning ----------
            looks_like_markup = "<" in lower_text or "/>" in lower_text or "font-family" in lower_text
            if looks_like_markup and not any(font in lower_text for font in STANDARD_FONTS):
                penalties["font_warning"] = self.PENALTY_WEIGHTS["font_warning"]
                feedback.append(f"⚠️ Resume contains markup-like content. When exporting to PDF/DOCX, use standard fonts: {', '.join(sorted(STANDARD_FONTS))}.")

            # ---------- 7) Keyword coverage (job description) ----------
            keyword_coverage = 0.0
            if job_description:
                jd_tokens = self._extract_candidate_keywords(job_description)
                if jd_tokens:
                    matched = self._count_matches(lower_text, jd_tokens)
                    keyword_coverage = matched / len(jd_tokens)
                    # scale bonus by coverage ratio
                    bonuses["keyword_coverage"] = self.BONUS_WEIGHTS["keyword_coverage"] * keyword_coverage

                    if keyword_coverage < self.KEYWORD_COVERAGE_THRESHOLDS["fair"]:
                        penalties["low_keyword_coverage"] = self.PENALTY_WEIGHTS["low_keyword_coverage"]
                        feedback.append(
                            f"🔍 Low JD keyword coverage ({matched}/{len(jd_tokens)} matched). Tailor bullet points and skills to the job description."
                        )
                    elif keyword_coverage < self.KEYWORD_COVERAGE_THRESHOLDS["good"]:
                        feedback.append(
                            f"🔎 Some JD keywords present ({matched}/{len(jd_tokens)}). Add a few more role-specific keywords."
                        )
                    else:
                        feedback.append(f"✅ Good JD keyword coverage ({matched}/{len(jd_tokens)}).")

            # ---------- 8) Industry tailoring heuristic ----------
            if industry:
                if industry.lower() not in lower_text:
                    # not a strict penalty — just a mild notice
                    feedback.append(f"🌐 Consider tailoring resume language for the '{industry}' industry (keywords, tool names, domain terms).")

        except Exception as exc:
            logger.exception("ATS analysis failed")
            return ATSCompliance(score=0, feedback=[f"🛑 Analysis error: {exc}"], tier=ComplianceTier.POOR)

        # ---------- Score aggregation (deterministic) ----------
        score = float(self.BASE_SCORE)

        # Apply penalties (subtract)
        total_penalties = sum(penalties.values())
        score -= total_penalties

        # Apply bonuses (add)
        total_bonuses = sum(bonuses.values())
        score += total_bonuses

        # Keyword coverage is already included as a scaled bonus; ensure not double-counted

        # Normalize & clamp
        score = int(max(0, min(self.BASE_SCORE, round(score))))

        tier = self._determine_tier(score)

        # If no feedback collected, positive default
        if not feedback:
            feedback = ["✅ Resume appears ATS-friendly."]

        return ATSCompliance(score=score, feedback=feedback, tier=tier)

    # -------------------------
    # Helper utilities
    # -------------------------
    def _determine_tier(self, score: int) -> ComplianceTier:
        if score >= 850:
            return ComplianceTier.EXCELLENT
        if score >= 650:
            return ComplianceTier.GOOD
        if score >= 400:
            return ComplianceTier.FAIR
        return ComplianceTier.POOR

    def _tokenize(self, text: str) -> List[str]:
        # Use WORD_PATTERN from utils for consistent tokenization
        return [w.lower() for w in WORD_PATTERN.findall(text)]

    def _extract_candidate_keywords(self, jd: str) -> List[str]:
        """
        Simple JD keyword extraction:
        - tokenizes with WORD_PATTERN
        - removes stopwords
        - returns unique tokens sorted by occurrence (simple frequency)
        """
        tokens = self._tokenize(jd)
        freq: Dict[str, int] = {}
        for t in tokens:
            if t in STOPWORDS:
                continue
            freq[t] = freq.get(t, 0) + 1
        # keep tokens sorted by frequency (desc)
        sorted_tokens = sorted(freq.items(), key=lambda kv: (-kv[1], kv[0]))
        return [t for t, _ in sorted_tokens]

    def _count_matches(self, text: str, keywords: List[str]) -> int:
        """
        Count how many distinct keyword tokens from JD appear in the resume text.
        Uses simple token matching (can be extended to phrase/ngram matching).
        """
        text_tokens = set(self._tokenize(text))
        matched = sum(1 for k in set(keywords) if k in text_tokens)
        return matched

