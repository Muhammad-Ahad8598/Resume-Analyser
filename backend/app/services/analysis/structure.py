from typing import List, Dict, Optional, Any
import re

# ===== Constants & Patterns =====
# SECTION_KEYWORDS = [
#     "experience", "work experience", "employment",
#     "education", "summary", "profile", "objective",
#     "skills", "technical skills", "projects",
#     "certifications", "achievements", "publications",
#     "work history", "PROFESSIONAL SUMMARY", "TECHNICAL SKILLS",
# ]


SECTION_KEYWORDS = [
    # Experience
    "experience","experiences","work experience","professional experience",
    "employment","employment history","work history","career history",
    "job history","positions","roles","professional background",

    # Summary / Profile
    "summary","professional summary","career summary",
    "profile","professional profile",
    "objective","career objective","job objective",
    "about","about me","overview","introduction",

    # Skills
    "skills","skill","technical skills","core skills",
    "key skills","hard skills","soft skills",
    "competencies","expertise","technologies","tech stack",
    "tools","languages","frameworks","platforms",

    # Education
    "education","educational background","academic background",
    "academics","academic qualifications","qualifications",
    "degrees","certifications","certification",
    "training","courses","coursework","learning",

    # Projects
    "projects","project","personal projects","academic projects",
    "professional projects","key projects","case studies",
    "portfolio","work samples",

    # Achievements
    "achievements","accomplishments","awards","honors",
    "recognition","milestones","successes",

    # Publications / Research
    "publications","publication","research","research work",
    "papers","journals","articles","patents","thesis",

    # Leadership / Extra
    "leadership","responsibilities","activities","extracurricular",
    "volunteer","volunteering","community","organizations",
    "affiliations","memberships",

    # Misc ATS sections
    "certifications and training","skills and abilities",
    "experience and projects","technical expertise",
    "professional details","additional information",
    "interests","hobbies","personal interests",
    "references","references available"
]




SECTION_PATTERNS = re.compile(
    r"^\s*(" + "|".join(re.escape(k) for k in SECTION_KEYWORDS) + r")\b",
    re.I | re.M
)

BULLET_RE = re.compile(r"^\s*[-•*]\s+", re.M)
DATE_RE = re.compile(
    r"(?:\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\.?\s+\d{4}\b|\b\d{4}\b|\b\d{1,2}/\d{4}\b)",
    re.I
)
CONTACT_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
CONTACT_PHONE = re.compile(
    r"(?:\+?\d{1,3}[\s-]?)?(?:\(?\d{3,4}\)?[\s-]?)?\d{3,4}[\s-]?\d{3,4}"
)
METRIC_RE = re.compile(r"\b(\d{1,3}(?:,\d{3})*|\d+)%?|\b\d+\+?\b")

# SECTION_ALIASES: Dict[str, List[str]] = {
#     "experience": ["experience", "work history", "professional experience", "employment history"],
#     "education": ["education", "academic", "qualifications", "academics"],
#     "skills": ["skills", "technical skills", "core competencies", "TECHNICAL SKILLS"],
#     "projects": ["projects", "project", "personal projects", "portfolio"],
#     "certifications": ["certifications", "certificates", "licenses"],
#     "summary": ["summary", "profile", "career summary", "professional summary", "PROFESSIONAL SUMMARY"],
#     "contact": ["contact", "contact information", "phone", "email"]
# }



SECTION_ALIASES: Dict[str, list[str]] = {
    "experience": [
        "experience", "experiences", "work experience", "professional experience",
        "employment", "employment history", "work history", "career history",
        "job history", "positions", "roles", "professional background",
        "experience and projects"
    ],
    "education": [
        "education", "educational background", "academic background",
        "academics", "academic qualifications", "qualifications",
        "degrees", "certifications", "certification", "training",
        "courses", "coursework", "learning"
    ],
    "skills": [
        "skills", "skill", "technical skills", "core skills",
        "key skills", "hard skills", "soft skills",
        "competencies", "expertise", "technologies", "tech stack",
        "tools", "languages", "frameworks", "platforms",
        "skills and abilities", "technical expertise"
    ],
    "projects": [
        "projects", "project", "personal projects", "academic projects",
        "professional projects", "key projects", "case studies",
        "portfolio", "work samples", "experience and projects"
    ],
    "certifications": [
        "certifications", "certification", "certificates", "licenses",
        "certifications and training", "training"
    ],
    "summary": [
        "summary", "professional summary", "career summary",
        "profile", "professional profile", "objective",
        "career objective", "job objective", "about", "about me",
        "overview", "introduction"
    ],
    "achievements": [
        "achievements", "accomplishments", "awards", "honors",
        "recognition", "milestones", "successes"
    ],
    "publications": [
        "publications", "publication", "research", "research work",
        "papers", "journals", "articles", "patents", "thesis"
    ],
    "leadership": [
        "leadership", "responsibilities", "activities", "extracurricular",
        "volunteer", "volunteering", "community", "organizations",
        "affiliations", "memberships"
    ],
    "misc": [
        "additional information", "interests", "hobbies", "personal interests",
        "references", "references available", "professional details"
    ],
    "contact": [
        "contact", "contact information", "phone", "email"
    ]
}




def _normalize_heading(h: str) -> str:
    h = h.strip().lower()
    for canonical, aliases in SECTION_ALIASES.items():
        for alias in aliases:
            if alias.lower() in h:
                return canonical
    return h or "unknown"


def split_sections(text: str) -> Dict[str, str]:
    """
    Splits resume into sections using SECTION_PATTERNS.
    Returns mapping canonical_section -> content text.
    """
    headings = [(m.start(), m.end(), m.group(0).strip()) for m in SECTION_PATTERNS.finditer(text)]

    if not headings:
        return {"body": text.strip()}

    sections = {}
    headings_sorted = sorted(headings, key=lambda x: x[0])

    for idx, (s, e, raw_h) in enumerate(headings_sorted):
        start = e
        end = headings_sorted[idx + 1][0] if idx + 1 < len(headings_sorted) else len(text)
        heading_clean = raw_h.replace("\n", "").replace("\r", "").replace(":", "").strip()
        heading_norm = _normalize_heading(heading_clean)
        content = text[start:end].strip()
        sections.setdefault(heading_norm, "")
        sections[heading_norm] += ("\n" + content).strip()

    return sections


class StructureAnalysis:
    """
    ATS style structure analysis — realistic improvements.
    """

    # Section weights for overall ATS score
    SECTION_WEIGHTS = {
        "contact_info": 5,
        "summary": 10,
        "skills": 25,
        "experience": 30,
        "projects": 15,
        "education": 10,
        "certifications": 5
    }

    async def analyze(
        self,
        resume_text: str,
        job_description: Optional[str] = None,
        industry: Optional[str] = None,
    ) -> Dict[str, Any]:

        sections_data = {
            "contact_info": {"status": "Not Present", "issues": [], "score": 0},
            "summary": {"status": "Not Present", "issues": [], "score": 0},
            "skills": {"status": "Not Present", "issues": [], "score": 0},
            "experience": {"status": "Not Present", "issues": [], "score": 0},
            "education": {"status": "Not Present", "issues": [], "score": 0},
            "projects": {"status": "Not Present", "issues": [], "score": 0},
            "certifications": {"status": "Not Present", "issues": [], "score": 0}
        }

        text = (resume_text or "").strip()
        if not text:
            sections_data["overall_score"] = 0
            return sections_data

        sections = split_sections(text)

        # ===== Contact Info =====
        found_email = CONTACT_EMAIL.search(text)
        found_phone = CONTACT_PHONE.search(text)
        if found_email or found_phone:
            sections_data["contact_info"]["status"] = "Present"
            sections_data["contact_info"]["score"] = 100
        contact_issues = []
        if not found_email:
            contact_issues.append("Add a professional email address.")
        if not found_phone:
            contact_issues.append("Add a reachable phone number (+ country code if abroad).")
        sections_data["contact_info"]["issues"] = contact_issues

        # ===== Summary =====
        summary = sections.get("summary", "")
        if summary:
            sections_data["summary"]["status"] = "Present"
            word_count = len(summary.split())
            has_metric = bool(METRIC_RE.search(summary))
            score = 70
            if word_count < 20:
                sections_data["summary"]["issues"].append(
                    "Summary is too short — expand to 2–3 sentences including role, key skills, and measurable achievements."
                )
                score -= 20
            elif word_count > 120:
                sections_data["summary"]["issues"].append(
                    "Summary too long — reduce to 3–4 concise lines focusing on role, skills, and measurable impact."
                )
                score -= 10
            if not has_metric:
                sections_data["summary"]["issues"].append(
                    "Summary lacks measurable results — include at least one achievement metric."
                )
                score -= 15
            sections_data["summary"]["score"] = max(0, min(100, score))
        else:
            sections_data["summary"]["issues"].append(
                "Add a Summary/Profile section (2–4 impactful lines) including role, skills, and key achievements."
            )
            sections_data["summary"]["score"] = 0

        # ===== Skills =====
        skills = sections.get("skills", "")
        if skills:
            sections_data["skills"]["status"] = "Present"
            raw = re.split(r"[,;•\-\n]+", skills)
            raw = [s.strip() for s in raw if s.strip()]
            unique = len(set(raw))
            score = min(100, unique * 5)
            if unique < 5:
                sections_data["skills"]["issues"].append(f"Only {unique} skills — add 8–12 relevant technical skills.")
                score -= 30
            if unique > 40:
                sections_data["skills"]["issues"].append("Too many skills — reduce to core 12–18.")
                score -= 10
            tech_skills = sum(1 for s in raw if re.search(r"(python|django|react|aws|docker|sql|js|api)", s, re.I))
            if tech_skills == 0:
                sections_data["skills"]["issues"].append("Skills missing clear technical keywords — ATS may under-rank.")
                score -= 20
            sections_data["skills"]["score"] = max(0, min(100, score))
        else:
            sections_data["skills"]["issues"].append("No Skills section — add a clear technical skills list.")
            sections_data["skills"]["score"] = 0

        # ===== Education =====
        edu = sections.get("education", "")
        if edu:
            sections_data["education"]["status"] = "Present"
            score = 100
            if not re.search(r"\b(bachelor|master|bs|ms|phd|bsc|msc)\b", edu, re.I):
                sections_data["education"]["issues"].append("Add degree name (e.g., BS Computer Science).")
                score -= 25
            if not re.search(r"\b(19|20)\d{2}\b", edu):
                sections_data["education"]["issues"].append("Add graduation/completion year.")
                score -= 20
            if not re.search(r"\b(university|college|institute|academy)\b", edu, re.I):
                sections_data["education"]["issues"].append("Add institution name.")
                score -= 20
            sections_data["education"]["score"] = max(0, min(100, score))
        else:
            sections_data["education"]["issues"].append("Missing Education section — essential for ATS parsing.")
            sections_data["education"]["score"] = 0

        # ===== Experience =====
        exp = sections.get("experience", "")
        if exp:
            sections_data["experience"]["status"] = "Present"
            entries = re.split(r"\n{2,}", exp)
            valid = [e for e in entries if len(e.strip()) > 30]
            if not valid:
                sections_data["experience"]["issues"].append(
                    "Experience section exists but empty — format with role, company, dates, bullets."
                )
                sections_data["experience"]["score"] = 30
            else:
                dated = sum(1 for e in valid if DATE_RE.search(e))
                measured = sum(1 for e in valid if METRIC_RE.search(e))
                score = 60
                if dated > 0:
                    score += min(20, dated * 10)
                if measured > 0:
                    score += min(20, measured * 10)
                if dated < len(valid):
                    sections_data["experience"]["issues"].append("Some roles missing dates (Month YYYY – Month YYYY).")
                    score -= 15
                if measured == 0:
                    sections_data["experience"]["issues"].append("No quantifiable metrics — add KPIs, revenue %, reduced time %, etc.")
                    score -= 25
                sections_data["experience"]["score"] = max(0, min(100, score))
        else:
            sections_data["experience"]["issues"].append("Add internships/projects/volunteering to prove hands-on skill.")
            sections_data["experience"]["score"] = 0

        # ===== Projects =====
        prj = sections.get("projects", "")
        if prj:
            sections_data["projects"]["status"] = "Present"
            entries = re.split(r"\n{2,}", prj)
            score = 70
            for p in entries:
                if len(p.strip()) > 50:
                    score += 5
            if score > 100:
                score = 100
            sections_data["projects"]["score"] = score
        else:
            sections_data["projects"]["issues"].append("Add projects section to showcase practical skills.")
            sections_data["projects"]["score"] = 0

        # ===== Certifications =====
        cert = sections.get("certifications", "")
        if cert:
            sections_data["certifications"]["status"] = "Present"
            sections_data["certifications"]["score"] = 100
        else:
            sections_data["certifications"]["issues"].append("Add relevant certifications to increase ATS score.")
            sections_data["certifications"]["score"] = 0

        # ===== ATS-style Overall Score =====
        overall_score = 0
        for sec, weight in self.SECTION_WEIGHTS.items():
            sec_score = sections_data[sec]["score"]
            overall_score += (sec_score / 100) * weight

        overall_score = max(0, min(100, round(overall_score)))
        sections_data["overall_score"] = overall_score

        return sections_data
