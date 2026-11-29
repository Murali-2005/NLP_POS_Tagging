"""
Tests for GrammAI Preprocessing Module
"""

import pytest
from src.preprocessing import (
    normalize_whitespace,
    segment_sentences,
    tokenize_words,
    is_stopword,
    extract_vocabulary_stats
)


def test_normalize_whitespace():
    raw = "  This   is   a   test.\n\n\n\nAnother   line.  "
    cleaned = normalize_whitespace(raw)
    assert "   " not in cleaned
    assert cleaned.startswith("This")
    assert cleaned.endswith("line.")


def test_segment_sentences():
    text = "She goes to college every day. They are playing cricket! Is Dr. Smith coming? Yes, he is."
    sentences = segment_sentences(text)
    assert len(sentences) >= 3
    assert sentences[0] == "She goes to college every day."
    assert "playing cricket!" in sentences[1]


def test_tokenize_words():
    text = "The intelligent student completed the assignment quickly."
    tokens = tokenize_words(text, keep_punctuation=True)
    assert "intelligent" in tokens
    assert "assignment" in tokens
    assert "." in tokens
    assert len(tokens) == 8


def test_is_stopword():
    assert is_stopword("the") is True
    assert is_stopword("and") is True
    assert is_stopword("intelligent") is False
    assert is_stopword("assignment") is False


def test_extract_vocabulary_stats():
    text = "Natural language processing is useful. Language processing helps students."
    stats = extract_vocabulary_stats(text)
    assert stats["total_tokens"] > 0
    assert stats["unique_tokens"] > 0
    assert stats["lexical_diversity"] > 0.0
