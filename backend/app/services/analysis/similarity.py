
from typing import Optional, Dict, List
from sentence_transformers import SentenceTransformer, util

from .base import BaseAnalysis
from ..utils import MIN_WORD_COUNT


# -------------------------------
# AI MODEL (loaded once)
# -------------------------------
_embedding_model = SentenceTransformer("all-MiniLM-L6-v2")


class SimilarityAnalysis(BaseAnalysis):
    """
    Computes semantic similarity using AI embeddings + cosine similarity.
    Returns overall score 0–100.
    """

    async def analyze(
        self,
        resume_text: str,
        job_description: Optional[str] = None,
        industry: Optional[str] = None,
        weights: Optional[Dict[str, float]] = None,
    ) -> float:
        try:
            # -------------------------------
            # Fallback: no JD / industry
            # -------------------------------
            if not job_description and not industry:
                basic_score = await self._calculate_basic_score(resume_text)
                return round(basic_score * 100, 2)

            reference_parts: List[str] = []
            reference_keys: List[str] = []

            if job_description:
                reference_parts.append(job_description)
                reference_keys.append("job_description")

            if industry:
                reference_parts.append(industry)
                reference_keys.append("industry")

            # -------------------------------
            # AI EMBEDDINGS (CORE CHANGE)
            # -------------------------------
            texts = [resume_text] + reference_parts
            embeddings = _embedding_model.encode(texts, convert_to_tensor=True)

            resume_vec = embeddings[0:1]
            reference_vecs = embeddings[1:]

            similarities = util.cos_sim(resume_vec, reference_vecs).flatten().tolist()

            # -------------------------------
            # Weighted similarity (optional)
            # -------------------------------
            if weights:
                aligned_weights = [weights.get(k, 1.0) for k in reference_keys]
                total_weight = sum(aligned_weights) or 1.0
                score = sum(s * w for s, w in zip(similarities, aligned_weights)) / total_weight
            else:
                score = sum(similarities) / len(similarities)

            # Normalize to 0–100
            final_score = round(score * 100, 2)
            return min(100, max(0, final_score))

        except Exception:
            # AI failure → safe fallback
            return 0.0

    # --------------------------------------------------
    # Basic scoring when no JD / industry is available
    # --------------------------------------------------
    async def _calculate_basic_score(self, resume_text: str) -> float:
        word_count = len(self._word_pattern.findall(resume_text or ""))

        if word_count < MIN_WORD_COUNT:
            return 0.3

        score = 0.3 + (word_count / 1000.0)
        return min(score, 1.0)














# from typing import Optional, Dict, List
# import re
# from sentence_transformers import SentenceTransformer, util
# from .base import BaseAnalysis
# from ..utils import MIN_WORD_COUNT




# # -------------------------------
# # AI MODEL (loaded once)
# # -------------------------------
# _embedding_model = SentenceTransformer("all-MiniLM-L6-v2")


# class SimilarityAnalysis(BaseAnalysis):
#     """
#     ATS Skill-based Matching:
#     - Compares resume skills ↔ job skills
#     - Compares resume projects ↔ job requirements
#     - Compares years/level of experience
#     Returns structured scores with overall match.
#     """

#     async def analyze(
#         self,
#         resume_text: str,
#         job_description: Optional[str] = None,
#     ) -> Dict[str, float]:

#         if not resume_text or not job_description:
#             return {"overall_match_percent": 0.0,
#                     "skill_match_percent": 0.0,
#                     "project_match_percent": 0.0,
#                     "experience_match_percent": 0.0}

#         # 1️⃣ Extract skills
#         resume_skills = self._extract_skills(resume_text)
#         jd_skills = self._extract_skills(job_description)
#         skill_score = self._semantic_list_match(resume_skills, jd_skills)

#         # 2️⃣ Extract projects / requirements
#         project_score = self._project_match(resume_text, job_description)

#         # 3️⃣ Compare experience
#         experience_score = self._experience_match(resume_text, job_description)

#         # 4️⃣ Compute weighted overall score
#         overall = round((skill_score * 0.5) + (project_score * 0.3) + (experience_score * 0.2), 2)

#         return {
#             "skill_match_percent": skill_score,
#             "project_match_percent": project_score,
#             "experience_match_percent": experience_score,
#             "overall_match_percent": overall
#         }

#     # -------------------------------
#     # Skill Extraction & Matching
#     # -------------------------------
#      #Basic scoring when no JD / industry is available
#          # --------------------------------------------------
#     async def _calculate_basic_score(self, resume_text: str) -> float:
#         word_count = len(self._word_pattern.findall(resume_text or ""))
#         if word_count < MIN_WORD_COUNT:
#             return 0.3
#             score = 0.3 + (word_count / 1000.0)
#         return min(score, 1.0)




#     def _semantic_list_match(self, resume_items: List[str], jd_items: List[str]) -> float:
#         """
#         Compare two lists (skills or projects) using embeddings.
#         Returns % of JD items matched.
#         """
#         if not resume_items or not jd_items:
#             return 0.0

#         resume_vecs = _embedding_model.encode(resume_items, convert_to_tensor=True)
#         jd_vecs = _embedding_model.encode(jd_items, convert_to_tensor=True)

#         similarity = util.cos_sim(resume_vecs, jd_vecs)
#         matched_count = (similarity.max(dim=1).values > 0.7).sum().item()

#         return round((matched_count / len(jd_items)) * 100, 2)

#     # -------------------------------
#     # Project ↔ Job requirement matching
#     # -------------------------------
#     def _project_match(self, resume_text: str, job_description: str) -> float:
#         resume_projects = self._extract_projects(resume_text)
#         jd_reqs = self._extract_requirements(job_description)
#         return self._semantic_list_match(resume_projects, jd_reqs)

#     def _extract_projects(self, text: str) -> List[str]:
#         return re.findall(r"project[:\-]\s*(.+)", text.lower())

#     def _extract_requirements(self, text: str) -> List[str]:
#         return re.findall(r"require[s|d]?\s*(.+)", text.lower())

#     # -------------------------------
#     # Experience Level Matching
#     # -------------------------------
#     def _experience_match(self, resume_text: str, job_description: str) -> float:
#         resume_years = self._extract_years(resume_text)
#         jd_years = self._extract_years(job_description)
#         if not resume_years or not jd_years:
#             return 50.0
#         return 100.0 if resume_years >= jd_years else round((resume_years / jd_years) * 100, 2)

#     def _extract_years(self, text: str) -> int:
#         match = re.search(r"(\d+)\+?\s+years?", text.lower())
#         return int(match.group(1)) if match else 0
