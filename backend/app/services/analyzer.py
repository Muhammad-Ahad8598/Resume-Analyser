import asyncio
import logging
from concurrent.futures import ThreadPoolExecutor
from typing import Optional, Dict, Any, List

from .parsers import PDFParser, DOCXParser
from .analysis.structure import StructureAnalysis
from .analysis.formatting import FormattingAnalysis
from .analysis.similarity import SimilarityAnalysis
from .analysis.keywords import KeywordAnalysis
from .analysis.ats import ATSAnalysis

from ..schemas.analysis import AnalysisResult
from .utils import PDF_MAGIC_NUMBER, DOCX_MAGIC_NUMBER, DEFAULT_MAX_WORKERS

logger = logging.getLogger(__name__)

class ResumeAnalyzer:
    def __init__(self, max_workers: int = DEFAULT_MAX_WORKERS):
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.parsers = {
            PDF_MAGIC_NUMBER: PDFParser(),
            DOCX_MAGIC_NUMBER: DOCXParser(),
        }
        self.analyzers = {
            "similarity": SimilarityAnalysis(),
            "keywords": KeywordAnalysis(),
            "structure": StructureAnalysis(),
            "ats": ATSAnalysis(),
            "formatting": FormattingAnalysis(),
        }

    # ✅ Added async context support
    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        self.executor.shutdown(wait=True)

    async def analyze_resume(
        self,
        file_content: bytes = None,
        text: str = None,
        job_description: Optional[str] = None,
        industry: Optional[str] = None,
    ) -> Dict[str, Any]:
        try:
            self._validate_input(file_content, text)
            resume_text = await self._get_resume_text(file_content, text)

            if not resume_text.strip():
                raise ValueError("Resume content is empty or unreadable")

            sim_score, kws_data, struct_data, ats_data, fmt_data = await asyncio.gather(
                self.analyzers["similarity"].analyze(resume_text, job_description, industry),
                self.analyzers["keywords"].analyze(resume_text, job_description, industry),
                self.analyzers["structure"].analyze(resume_text, job_description, industry),
                self.analyzers["ats"].analyze(resume_text, job_description, industry),
                self.analyzers["formatting"].analyze(resume_text, job_description, industry),
            )

            struct_data = struct_data.model_dump() if hasattr(struct_data, "model_dump") else struct_data
            kws_data = kws_data.model_dump() if hasattr(kws_data, "model_dump") else kws_data

            overall_score = await self._calculate_overall_score(
                sim_score, kws_data, struct_data, ats_data, fmt_data
            )

            sections = {
                sec: {
                    "status": struct_data.get(sec, {}).get("status", "Not Present"),
                    "issues": struct_data.get(sec, {}).get("issues", []),
                    "score": struct_data.get(sec, {}).get("score", 0),
                }
                for sec in ["contact_info", "summary", "skills", "experience", "education", "projects", "certifications"]
            }

            sections["skills"]["status"] = "Present" if kws_data.get("matched_keywords") else "Not Present"
            sections["skills"]["matched_keywords"] = kws_data.get("matched_keywords", [])
            sections["skills"]["missing_keywords"] = kws_data.get("missing_keywords", [])
            sections["skills"]["score"] = kws_data.get("score", 0)

            keyword_match_summary = {
                "job_description_keywords": kws_data.get("job_description_keywords", []),
                "matched": kws_data.get("matched_keywords", []),
                "missing": kws_data.get("missing_keywords", []),
            }

            formatting_feedback = {
                "status": fmt_data.status,
                "suggestion": fmt_data.suggestion
            }


            recommendations = self._compile_recommendations(
                sections, keyword_match_summary, fmt_data
            )

            # optimized_text = None
            # if job_description:
                # optimized_text = await self._optimize_resume(resume_text, job_description)

            return {
                "overall_score": overall_score,
                "sections": sections,
                "keyword_match_summary": keyword_match_summary,
                "formatting_feedback": formatting_feedback,
                "recommendations": recommendations,
                # "optimized_text": optimized_text,
            }

        except Exception as e:
            logger.error(f"Analysis failed: {str(e)}", exc_info=True)
            raise

    # async def _calculate_overall_score(
    #     self, sim_score, kws_data, struct_data, ats_data, fmt_data
    # ) -> int:
    #     section_scores = [
    #         struct_data.get(sec, {}).get("score", 0)
    #         for sec in ["skills", "experience", "education", "projects", "summary", "contact_info"]
    #         if struct_data.get(sec)
    #     ]

    #     avg_section_score = sum(section_scores) / len(section_scores) if section_scores else 0

    #     overall = (
    #         (sim_score * 0.4) +
    #         (kws_data.get("score", 0) * 0.3) +
    #         (avg_section_score * 0.3)
    #     )

    #     return round(overall)

    async def _calculate_overall_score(
        self, sim_score, kws_data, struct_data, ats_data=None, fmt_data=None
    ) -> int:
        """
        Compute a realistic ATS-style overall score combining:
        - Resume section scores (weighted)
        - Keyword match score
        - Similarity score
        - Optional ATS/formatting adjustments
        """
    
        # Helper to safely extract score from dict or numeric
        def _get_score(value):
            if isinstance(value, dict):
                return float(value.get("score", 0))
            elif isinstance(value, (int, float)):
                return float(value)
            return 0
    
        # Section weights (typical ATS-style)
        section_weights = {
            "contact_info": 0.15,
            "summary": 0.10,
            "skills": 0.25,
            "experience": 0.25,
            "education": 0.15,
            "projects": 0.05,
            "certifications": 0.05
        }
    
        # Calculate weighted section score
        section_score_total = 0
        total_weight = 0
        for sec, weight in section_weights.items():
            score = _get_score(struct_data.get(sec, 0))
            section_score_total += score * weight
            total_weight += weight
    
        avg_section_score = section_score_total / total_weight if total_weight else 0
    
        # Normalize similarity and keyword scores to 0–100
        sim_score = min(max(float(sim_score), 0), 100)
        kws_score = min(max(_get_score(kws_data), 0), 100)
    
        # Combine all weighted components
        overall = (
            avg_section_score * 0.4 +   # Section score 40%
            kws_score * 0.3 +           # Keyword match 30%
            sim_score * 0.3             # Similarity 30%
        )
    
        # Optional: adjust for ATS/formatting if data provided
        if ats_data:
            overall *= 1 + (_get_score(ats_data) / 100 * 0.05)  # up to +5%
        if fmt_data:
            overall *= 1 + (_get_score(fmt_data) / 100 * 0.05)  # up to +5%
    
        # Clamp final score between 0–100
        overall = max(0, min(100, overall))
    
        return round(overall)
    

    # async def _calculate_overall_score(self, struct_data, fmt_data=None) -> int:
    #     """
    #     ATS-style linear scoring:
    #     - Each section has a fixed weight
    #     - Missing section = full penalty
    #     - No averaging, no hidden boosts
    #     """
    
    #     def _get_score(value):
    #         if isinstance(value, dict):
    #             return float(value.get("score", 0))
    #         if isinstance(value, (int, float)):
    #             return float(value)
    #         return 0.0
    
    #     # Fixed ATS weights (sum = 100)
    #     SECTION_WEIGHTS = {
    #         "contact_info": 5,
    #         "summary": 10,
    #         "skills": 25,
    #         "experience": 30,
    #         "projects": 15,
    #         "education": 10,
    #         "certifications": 5,
    #     }
    
    #     overall = 0.0
    
    #     # Linear weighted sum (core ATS logic)
    #     for section, weight in SECTION_WEIGHTS.items():
    #         raw_score = _get_score(struct_data.get(section, 0))  # 0–100
    #         overall += (raw_score / 100.0) * weight
    
    #     # Optional formatting penalty (NOT a boost)
    #     if fmt_data:
    #         fmt_score = _get_score(fmt_data)  # 0–100
    #         if fmt_score < 100:
    #             penalty = (100 - fmt_score) * 0.1  # max −10
    #             overall -= penalty
    
    #     # Clamp & return
    #     overall = max(0, min(100, overall))
    #     return round(overall)
    
    
    
    def _compile_recommendations(self, sections, keyword_summary, fmt_data) -> List[str]:
        recs = []
    
        # Add section-level issues (flatten if nested lists)
        for sec, data in sections.items():
            issues = data.get("issues", [])
            for i in issues:
                if isinstance(i, list):
                    recs.extend(i)
                else:
                    recs.append(i)
    
        # Add missing keyword hint if exists
        missing_keywords = keyword_summary.get("missing")
        if missing_keywords:
            recs.append(f"Add missing keywords like {', '.join(missing_keywords[:3])}")
    
        # Add formatting suggestions safely
        suggestions = getattr(fmt_data, "suggestion", [])
        if isinstance(suggestions, list):
            for s in suggestions:
                if isinstance(s, list):
                    recs.extend(s)  # flatten
                else:
                    recs.append(s)
        else:
            recs.append(str(suggestions))
    
        # Remove duplicates safely
        unique = []
        seen = set()
        for r in recs:
            if isinstance(r, str) and r not in seen:
                seen.add(r)
                unique.append(r)
    
        return unique[:5]
    
        

    def _validate_input(self, file_content, text):
        if not (file_content or text):
            raise ValueError("Either file_content or text must be provided")

    async def _get_resume_text(self, file_content, text):
        if file_content:
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(self.executor, self._parse_resume_file, file_content)
        return text.strip()

    def _parse_resume_file(self, file_bytes):
        if file_bytes.startswith(tuple(self.parsers.keys())):
            for magic, parser in self.parsers.items():
                if file_bytes.startswith(magic):
                    return parser.parse(file_bytes)
        return file_bytes.decode("utf-8", errors="ignore")

    async def _optimize_resume(self, resume_text, job_desc):
        kws = await self.analyzers["keywords"].analyze(resume_text, job_desc)
        missing = kws.get("missing_keywords") or []
        if not missing:
            return resume_text
        return f"{resume_text}\n\nSkills: {', '.join(missing)}"
