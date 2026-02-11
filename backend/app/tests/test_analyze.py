# # test for analyze.py

# import pytest
# from unittest.mock import patch, MagicMock
# from services.analyzer import (
#     ResumeAnalyzer,
#     extract_contact_info,
#     check_standard_fonts,
#     tokenize_and_remove_stopwords,
#     AnalysisResult,
#     PDF_MAGIC_NUMBER,
#     DOCX_MAGIC_NUMBER,
#     MAX_FILE_SIZE,
# )

# # Sample data
# SAMPLE_TEXT = """
# John Doe
# Email: john.doe@example.com
# Phone: +1 234-567-8901

# Experience
# - Software Engineer at ExampleCorp
# Education
# - BSc Computer Science
# Skills
# - Python, JavaScript, SQL
# """

# SAMPLE_PDF_BYTES = PDF_MAGIC_NUMBER + b" rest of fake pdf bytes"
# SAMPLE_DOCX_BYTES = DOCX_MAGIC_NUMBER + b" rest of fake docx bytes"

# def test_extract_contact_info():
#     info = extract_contact_info(SAMPLE_TEXT)
#     assert info["email"] == "john.doe@example.com"
#     assert "+1 234-567-8901" in info["phone"]

# def test_check_standard_fonts():
#     result = check_standard_fonts(SAMPLE_TEXT)
#     assert "font_check" in result

# def test_tokenize_and_remove_stopwords_spacy(monkeypatch):
#     # Simulate spaCy available
#     class DummyToken:
#         def __init__(self, text, is_stop, is_alpha):
#             self.text = text
#             self.is_stop = is_stop
#             self.is_alpha = is_alpha
#     class DummyDoc(list): pass
#     dummy_doc = DummyDoc([
#         DummyToken("Python", False, True),
#         DummyToken("is", True, True),
#         DummyToken("great", False, True),
#         DummyToken(".", False, False),
#     ])
#     monkeypatch.setattr("app.analyzer.nlp", lambda text: dummy_doc)
#     tokens = tokenize_and_remove_stopwords("Python is great.")
#     assert tokens == ["Python", "great"]

# def test_tokenize_and_remove_stopwords_nltk(monkeypatch):
#     # Simulate spaCy not available, NLTK available
#     monkeypatch.setattr("app.analyzer.nlp", None)
#     monkeypatch.setattr("app.analyzer.NLTK_STOPWORDS", {"is"})
#     monkeypatch.setattr("app.analyzer.word_tokenize", lambda text: ["Python", "is", "great"])
#     tokens = tokenize_and_remove_stopwords("Python is great.")
#     assert tokens == ["Python", "great"]

# def test_tokenize_and_remove_stopwords_fallback(monkeypatch):
#     # Simulate spaCy and NLTK not available
#     monkeypatch.setattr("app.analyzer.nlp", None)
#     monkeypatch.setattr("app.analyzer.NLTK_STOPWORDS", set())
#     tokens = tokenize_and_remove_stopwords("Python is great.")
#     assert "Python" in tokens and "great" in tokens

# def test_validate_input_raises():
#     analyzer = ResumeAnalyzer()
#     with pytest.raises(ValueError):
#         analyzer._validate_input(None, None)
#     with pytest.raises(ValueError):
#         analyzer._validate_input(b"x" * (MAX_FILE_SIZE + 1), None)

# def test_get_resume_text_pdf(monkeypatch):
#     analyzer = ResumeAnalyzer()
#     # Patch _extract_pdf_text
#     monkeypatch.setattr(analyzer, "_extract_pdf_text", lambda x: "PDF TEXT")
#     result = analyzer._get_resume_text(SAMPLE_PDF_BYTES, None)
#     assert result == "PDF TEXT"

# def test_get_resume_text_docx(monkeypatch):
#     analyzer = ResumeAnalyzer()
#     # Patch _extract_docx_text
#     monkeypatch.setattr(analyzer, "_extract_docx_text", lambda x: "DOCX TEXT")
#     result = analyzer._get_resume_text(SAMPLE_DOCX_BYTES, None)
#     assert result == "DOCX TEXT"

# def test_get_resume_text_text():
#     analyzer = ResumeAnalyzer()
#     result = analyzer._get_resume_text(None, "  Hello  ")
#     assert result == "Hello"

# def test_calculate_basic_score():
#     analyzer = ResumeAnalyzer()
#     text = "word " * 250
#     score = analyzer._calculate_basic_score(text)
#     assert score == 100.0
#     text = "word " * 10
#     score = analyzer._calculate_basic_score(text)
#     assert score == 0.0

# def test_get_keyword_analysis(monkeypatch):
#     analyzer = ResumeAnalyzer()
#     monkeypatch.setattr("app.analyzer.tokenize_and_remove_stopwords", lambda x: ["python", "python", "java"])
#     result = analyzer._get_keyword_analysis("irrelevant")
#     assert result == {"python": 2, "java": 1}

# def test_get_structure_analysis():
#     analyzer = ResumeAnalyzer()
#     text = "\nExperience\nEducation\nSkills\n"
#     result = analyzer._get_structure_analysis(text)
#     assert "Experience" in result and "Education" in result

# def test_check_ats_compliance():
#     analyzer = ResumeAnalyzer()
#     text = "This has <table> and <img src='foo.png'>"
#     result = analyzer._check_ats_compliance(text)
#     assert result["status"] == "non-compliant"
#     assert result["score"] == 0
#     assert len(result["issues"]) > 0

# def test_check_formatting():
#     analyzer = ResumeAnalyzer()
#     text = "• Bullet\n1. Numbered"
#     result = analyzer._check_formatting(text)
#     assert result["status"] == "needs improvement"

# def test_optimize_resume():
#     analyzer = ResumeAnalyzer()
#     text = "This has <table> and <img src='foo.png'>"
#     result = analyzer._optimize_resume(text)
#     assert "<table>" not in result and "<img" not in result

# @pytest.mark.asyncio
# async def test_analyze_resume(monkeypatch):
#     analyzer = ResumeAnalyzer()
#     # Patch all sub-methods to return dummy values
#     monkeypatch.setattr(analyzer, "_calculate_similarity", lambda x, y: 99.0)
#     monkeypatch.setattr(analyzer, "_get_keyword_analysis", lambda x: {"python": 2})
#     monkeypatch.setattr(analyzer, "_get_structure_analysis", lambda x: ["Experience"])
#     monkeypatch.setattr(analyzer, "_check_ats_compliance", lambda x: {"status": "compliant", "issues": [], "score": 100})
#     monkeypatch.setattr(analyzer, "_check_formatting", lambda x: {"status": "good", "suggestion": "OK"})
#     monkeypatch.setattr(analyzer, "_optimize_resume", lambda x: "Optimized")
#     monkeypatch.setattr("app.analyzer.extract_contact_info", lambda x: {"email": "a@b.com", "phone": "123"})
#     monkeypatch.setattr("app.analyzer.check_standard_fonts", lambda x: {"font_check": "ok"})
#     result = await analyzer.analyze_resume(text="dummy", job_description="desc")
#     assert isinstance(result, AnalysisResult)
#     assert result.score == 99.0
#     assert result.keywords == {"python": 2}
#     assert result.structure_feedback == ["Experience"]
#     assert result.ats_compliance["status"] == "compliant"
#     assert result.formatting["status"] == "good"
#     assert result.optimized_text == "Optimized"
#     assert result.contact_info["email"] == "a@b.com"
#     assert result.font_check["font_check"] == "ok"