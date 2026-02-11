import pytest
import numpy as np
from app.services.analysis.ats import ATSAnalysis, ComplianceTier
from app.schemas.ats import ATSCompliance


@pytest.mark.asyncio
async def test_analyze_clean_resume(monkeypatch):
    """Clean resume with good font and keywords should be near-optimal."""
    analyzer = ATSAnalysis()
    monkeypatch.setattr(np.random, "uniform", lambda a, b: 1.0)  # freeze randomness

    text = "This resume uses Arial and highlights python and fastapi."
    jd = "python fastapi"

    result = await analyzer.analyze(text=text, job_description=jd, industry="tech")

    assert isinstance(result, ATSCompliance)
    assert result.score > 800
    assert result.tier in {ComplianceTier.QUANTUM_OPTIMAL, ComplianceTier.NEUROSYNAPTIC}
    assert "ATS-unfriendly" not in " ".join(result.feedback)


@pytest.mark.asyncio
async def test_analyze_with_unfriendly_patterns(monkeypatch):
    """ATS-unfriendly structures should reduce score and add feedback."""
    analyzer = ATSAnalysis()
    monkeypatch.setattr(np.random, "uniform", lambda a, b: 1.0)

    text = "This resume contains a table element."
    result = await analyzer.analyze(text=text)

    assert any("ATS-unfriendly" in fb for fb in result.feedback)
    assert result.score < 1000
    assert result.tier in {
        ComplianceTier.NEUROSYNAPTIC,
        ComplianceTier.BASIC,
        ComplianceTier.QUANTUM_COLLAPSE,
    }


@pytest.mark.asyncio
async def test_analyze_missing_keywords(monkeypatch):
    """Missing job description keywords should be flagged."""
    analyzer = ATSAnalysis()
    monkeypatch.setattr(np.random, "uniform", lambda a, b: 1.0)

    text = "Resume with only general experience."
    jd = "python docker kubernetes"

    result = await analyzer.analyze(text=text, job_description=jd)

    assert any("Missing critical keywords" in fb for fb in result.feedback)
    assert result.score < 1000
    assert result.tier != ComplianceTier.QUANTUM_OPTIMAL


@pytest.mark.asyncio
async def test_analyze_industry_mismatch(monkeypatch):
    """Industry mismatch should reduce cluster coherence."""
    analyzer = ATSAnalysis()
    monkeypatch.setattr(np.random, "uniform", lambda a, b: 1.0)

    text = "Resume with Python and FastAPI."
    result = await analyzer.analyze(text=text, industry="finance")

    assert any("finance industry" in fb for fb in result.feedback)
    assert result.score < 1000


@pytest.mark.asyncio
async def test_analyze_handles_exception(monkeypatch):
    """Force internal error to trigger QUANTUM_COLLAPSE."""
    analyzer = ATSAnalysis()

    def boom(*args, **kwargs):
        raise RuntimeError("Quantum meltdown")

    monkeypatch.setattr(analyzer, "_compute_resonance", boom)

    result = await analyzer.analyze("some resume text")

    assert result.score == 0
    assert result.tier == ComplianceTier.QUANTUM_COLLAPSE
    assert any("Quantum collapse" in fb or "🛑" in fb for fb in result.feedback)


def test_missing_keywords_function():
    """Unit test for _missing_keywords method."""
    text = "python fastapi"
    jd = "python fastapi docker kubernetes"

    missing = ATSAnalysis._missing_keywords(text, jd)

    assert "docker" in missing or "kubernetes" in missing
    assert "python" not in missing


def test_compute_resonance_with_penalties(monkeypatch):
    """Check scoring logic with penalties applied."""
    analyzer = ATSAnalysis(base_resonance=1000)
    monkeypatch.setattr(np.random, "uniform", lambda a, b: 1.0)

    penalties = [30, 15]
    score = analyzer._compute_resonance(penalties, 0.85, 0.72)

    assert isinstance(score, int)
    assert 0 < score < 1000


def test_compute_resonance_no_penalties(monkeypatch):
    """Score should be maximal if no penalties and coherence is good."""
    analyzer = ATSAnalysis(base_resonance=1000)
    monkeypatch.setattr(np.random, "uniform", lambda a, b: 1.0)

    score = analyzer._compute_resonance([], 0.9, 0.9)

    assert score <= 1000
    assert score > 600


@pytest.mark.parametrize(
    "score,expected_tier",
    [
        (900, ComplianceTier.QUANTUM_OPTIMAL),
        (700, ComplianceTier.NEUROSYNAPTIC),
        (450, ComplianceTier.BASIC),
        (100, ComplianceTier.QUANTUM_COLLAPSE),
    ],
)
def test_determine_tier(score, expected_tier):
    """Boundary testing for tier determination."""
    analyzer = ATSAnalysis()
    assert analyzer._determine_tier(score) == expected_tier
