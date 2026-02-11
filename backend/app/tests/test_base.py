import pytest
import asyncio
from typing import Dict, Any

from app.services.analysis.base import BaseAnalysis


# --- Dummy subclass for testing ---
class DummyAnalysis(BaseAnalysis):
    async def analyze(
        self,
        resume_text: str,
        job_description: str = None,
        industry: str = None
    ) -> Dict[str, Any]:
        return {"resume_text": resume_text, "job_description": job_description, "industry": industry}


@pytest.mark.asyncio
async def test_extract_keywords_basic():
    analyzer = DummyAnalysis()
    text = "Python Django REST API developer with strong problem solving skills"
    keywords = await analyzer.extract_keywords(text)

    assert isinstance(keywords, list)
    assert "python" in keywords or "django" in keywords
    assert all(isinstance(k, str) for k in keywords)


@pytest.mark.asyncio
async def test_extract_keywords_empty_text():
    analyzer = DummyAnalysis()
    keywords = await analyzer.extract_keywords("   ")
    assert keywords == []


@pytest.mark.asyncio
async def test_preprocess_removes_stopwords():
    analyzer = DummyAnalysis()
    text = "The quick brown fox jumps over a lazy dog"
    tokens = analyzer._preprocess(text)

    # "the" and "a" should be removed if in STOPWORDS
    assert "the" not in tokens
    assert "a" not in tokens
    assert "quick" in tokens
    assert "brown" in tokens


@pytest.mark.asyncio
async def test_analyze_dummy():
    analyzer = DummyAnalysis()
    result = await analyzer.analyze("Resume text", "Job description", "IT")
    assert result["resume_text"] == "Resume text"
    assert result["job_description"] == "Job description"
    assert result["industry"] == "IT"
