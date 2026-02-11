from typing import Optional, List
import re

from ..utils import BULLET_PATTERNS, HEADING_PATTERNS, STANDARD_FONTS
from app.schemas.ats import FormattingCheck

# Regex helpers
MULTI_SPACE = re.compile(r" {2,}")
TABLE_LIKE = re.compile(r"(\|.+\|)|\t")
PAGE_BREAK = re.compile(r"[\x0c\f]")
WEIRD_CHARS = re.compile(r"[^\x09\x0A\x0D\x20-\x7E\u00A0-\u024F]")
LINE_CHAR = re.compile(r".{100,}")
BULLET_MARKER = re.compile(r"^\s*([-•*·–—]|[0-9]+\.)\s+")
INDENT_RE = re.compile(r"^(\s+)\S")


class FormattingAnalysis:
    """
    ATS-compatible formatting checks for resumes.
    Outputs each issue as a separate string in a list.
    """

    async def analyze(
        self,
        text: str,
        job_description: Optional[str] = None,
        industry: Optional[str] = None,
    ) -> FormattingCheck:

        if not text or not text.strip():
            return FormattingCheck(
                status="Needs Improvement",
                suggestion=["Empty or unreadable resume text."],
                formatting_issues=["Unable to detect formatting (empty text)."],
            )

        issues: List[str] = []
        notes: List[str] = []
        lines = text.splitlines()
        total_lines = len(lines) or 1

        # ----- High-priority formatting issues -----
        if PAGE_BREAK.search(text):
            issues.append("Page break characters detected; remove them.")
        if WEIRD_CHARS.search(text):
            issues.append("Non-standard characters detected; clean encoding.")
        if len(MULTI_SPACE.findall(text)) > max(5, total_lines // 10):
            issues.append("Multiple consecutive spaces; flatten into single-column layout.")
        if TABLE_LIKE.search(text):
            issues.append("Table-like structures detected; convert to simple lines or bullets.")
        long_lines = sum(1 for ln in lines if LINE_CHAR.search(ln))
        if long_lines:
            issues.append(f"{long_lines} very long lines (>100 chars); wrap for readability.")
        indented_lines = [ln for ln in lines if ln.startswith(" ") and ln.strip()]
        if indented_lines and (len(indented_lines) / total_lines) > 0.15:
            issues.append("Many indented lines; check alignment for ATS parsing.")

        # ----- Notes (less severe) -----
        bullet_matches = [ln for ln in lines if BULLET_MARKER.search(ln)]
        if not bullet_matches:
            notes.append("No bullet points detected; use bullets for responsibilities/achievements.")
        empty_lines = sum(1 for ln in lines if not ln.strip())
        empty_ratio = empty_lines / total_lines
        if empty_ratio < 0.03:
            notes.append("Very little vertical spacing; add blank lines between sections.")
        elif empty_ratio > 0.3:
            notes.append("High vertical spacing; ensure consistent formatting.")

        # ----- Section headings check -----
        heading_found = any(p.search(text) for p in HEADING_PATTERNS)
        if not heading_found:
            issues.append("Missing section headings (Experience, Education, Skills).")
        else:
            heading_lines = [ln.strip() for ln in lines if any(p.search(ln) for p in HEADING_PATTERNS)]
            heading_caps = sum(1 for h in heading_lines if h.isupper())
            heading_title = sum(1 for h in heading_lines if h.istitle() or h.lower() == h.title().lower())
            if heading_caps and heading_title:
                notes.append("Heading styles vary (ALL CAPS vs Title Case); apply consistently.")

        # ----- Compile suggestions list -----
        suggestion_lines: List[str] = issues + notes if (issues or notes) else ["Formatting looks good."]

        status = "Needs Improvement" if issues else ("Fair" if notes else "Good")

        # Return the Pydantic model instance directly
        return FormattingCheck(
            status=status,
            suggestion=suggestion_lines,
            formatting_issues=issues if issues else None,
        )