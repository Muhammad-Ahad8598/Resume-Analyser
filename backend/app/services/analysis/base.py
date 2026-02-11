"""
base.py
Core abstract analysis framework for resume/job text processing.

Provides:
- Abstract analyzer interface
- Token preprocessing with stopword removal
- Keyword extraction with TF-IDF (with graceful fallback)
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Any, Optional, List, Dict
from collections import Counter
from functools import lru_cache

from sklearn.feature_extraction.text import TfidfVectorizer

from ..utils import WORD_PATTERN, STOPWORDS, MAX_KEYWORDS


class BaseAnalysis(ABC):
    """
    Abstract base class for building resume or job-description analyzers.

    Responsibilities:
    - Provide a consistent interface for all analyzers
    - Handle text preprocessing
    - Provide keyword extraction via TF-IDF
    """

    def __init__(self, max_keywords: int = MAX_KEYWORDS) -> None:
        self.max_keywords = max_keywords
        self.vectorizer = self._create_vectorizer()

    # -------------------------------------------------------------------------
    # Vectorizer Factory
    # -------------------------------------------------------------------------
    @staticmethod
    def _create_vectorizer() -> TfidfVectorizer:
        """Returns a TF-IDF vectorizer tuned for short resume-style text."""
        return TfidfVectorizer(
            stop_words="english",
            max_features=MAX_KEYWORDS,
            ngram_range=(1, 2),
        )

    # -------------------------------------------------------------------------
    # Abstract Main Method
    # -------------------------------------------------------------------------
    @abstractmethod
    async def analyze(
        self,
        resume_text: str,
        job_description: Optional[str] = None,
        industry: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Perform analysis. Must be implemented by subclasses.

        Parameters:
            resume_text: Cleaned resume text
            job_description: Optional job description for comparison
            industry: Optional industry tag for contextual scoring
        """
        raise NotImplementedError

    # -------------------------------------------------------------------------
    # Text Preprocessing
    # -------------------------------------------------------------------------
    @lru_cache(maxsize=256)
    def _preprocess(self, text: str) -> List[str]:
        """
        Normalize text:
        - Extract alphabetic tokens (≥3 chars)
        - Lowercase
        - Remove stopwords
        """
        if not text:
            return []

        return [
            token.lower()
            for token in WORD_PATTERN.findall(text)
            if token.lower() not in STOPWORDS
        ]

    # -------------------------------------------------------------------------
    # Keyword Extraction
    # -------------------------------------------------------------------------
    async def extract_keywords(self, text: str) -> List[str]:
        """
        Extract top keywords using TF-IDF.
        Fallback: simple frequency-based ranking if TF-IDF returns no results.
        """
        tokens = self._preprocess(text)
        if not tokens:
            return []

        text_joined = " ".join(tokens)

        try:
            matrix = self.vectorizer.fit_transform([text_joined])
            scores = matrix.toarray()[0]
            features = self.vectorizer.get_feature_names_out()

            ranked = sorted(
                zip(features, scores),
                key=lambda x: x[1],
                reverse=True,
            )

            # Filter zero-score features and take top K
            keywords = [word for word, score in ranked if score > 0][:self.max_keywords]

            if keywords:
                return keywords

            raise ValueError("TF-IDF returned empty feature set")

        except Exception:
            # Fallback to frequency-based keywords
            counts = Counter(tokens)
            return [word for word, _ in counts.most_common(self.max_keywords)]
