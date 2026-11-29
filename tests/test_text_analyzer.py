"""
Tests for GrammAI Text Analyzer Module
"""

import pytest
from src.text_analyzer import (
    analyze_text,
    count_syllables,
    compute_readability_metrics,
    generate_pos_pie_chart,
    generate_category_bar_chart
)


def test_analyze_text_counts():
    text = "The intelligent student completed the assignment quickly. Natural language processing is fascinating."
    res = analyze_text(text)
    
    assert res["total_sentences"] == 2
    assert res["total_words"] == 12
    assert res["total_characters"] > 0
    assert res["avg_sentence_length"] > 0
    assert res["noun_count"] > 0
    assert res["verb_count"] > 0
    assert "readability" in res


def test_readability_metrics():
    # 100 words, 5 sentences, 150 syllables
    metrics = compute_readability_metrics(100, 5, 150)
    assert 0 <= metrics["flesch_reading_ease"] <= 100
    assert metrics["flesch_kincaid_grade"] > 0


def test_chart_generation():
    analysis = analyze_text("The student read an interesting book.")
    fig_pie = generate_pos_pie_chart(analysis["pos_distribution"])
    assert fig_pie is not None
    
    fig_bar = generate_category_bar_chart(analysis)
    assert fig_bar is not None


def test_empty_analysis():
    res = analyze_text("")
    assert res["total_words"] == 0
    assert res["total_sentences"] == 0
