# resume_scoring.py
COMMON_SKILLS = ["python", "django", "fastapi", "react", "sql", "aws"]

def score_resume(resume_text: str, jd_text: str):
    jd_skills = extract_skills(jd_text)
    resume_skills = extract_skills(resume_text)

    matched_skills = list(set(jd_skills) & set(resume_skills))
    missing_skills = list(set(jd_skills) - set(resume_skills))

    skill_score = (len(matched_skills)/ max(len(jd_skills), 1)) * 50

    experience_score, exp_detail = experience_match(resume_text, jd_text)
    keyword_score, kw_detail = keyword_match(resume_text, jd_text)

    overall_score = round(skill_score + experience_score + keyword_score, 2)

    red_flags = detect_red_flags(resume_text)

    return {
        "overall_score": overall_score,
        "scoring_breakdown": {
            "skills": {
                "score": round(skill_score,2),
                "max": 50,
                "matched": matched_skills,
                "missing": missing_skills
            },
            "experience": exp_detail,
            "keywords": kw_detail
        },
        "red_flags": red_flags,
        "matched_skills": matched_skills,
        "missing_critical_skills": missing_skills,
        "ai_summary": generate_summary(matched_skills, missing_skills)
    }

def extract_skills(text):
    return [skill for skill in COMMON_SKILLS if skill in text]

def experience_match(resume, jd):
    years_required = 3
    years_detected = 4 if "senior" in resume else 2
    role_match = "Backend Developer" if "backend" in resume else "Unknown"

    score = 0
    if years_detected >= years_required:
        score += 0.7 * 30
    else:
        score += (years_detected/years_required)*0.7*30

    if "backend" in resume and "backend" in jd:
        score += 0.3*30
    elif "junior" in resume:
        score += 0.15*30

    return round(score,2), {
        "score": round(score,2),
        "max":30,
        "years_required": years_required,
        "years_detected": years_detected,
        "role_match": role_match
    }

def keyword_match(resume, jd):
    resume_words = set(resume.split())
    jd_words = set(jd.split())
    matched_keywords = len(resume_words & jd_words)

    score = min((matched_keywords/50)*20, 20)
    return round(score,2), {
        "score": round(score,2),
        "max":20,
        "matched_keywords": matched_keywords
    }

def detect_red_flags(text):
    flags = []
    if text.count("intern") > 3:
        flags.append("Possible job hopping")
    if "expert" in text and "junior" in text:
        flags.append("Skill level inconsistency")
    return flags

def generate_summary(matched, missing):
    return f"Strong in {', '.join(matched[:3])}. Missing {', '.join(missing[:2])}."
