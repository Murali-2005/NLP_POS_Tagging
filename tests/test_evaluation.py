"""
Tests for GrammAI Evaluation Module
"""

import os
import pytest
from src.evaluation import evaluate_pos_taggers, evaluate_grammar_checker


def test_evaluate_pos_taggers():
    csv_path = "data/pos_evaluation.csv"
    if os.path.exists(csv_path):
        results = evaluate_pos_taggers(csv_path)
        assert "summary_table" in results
        assert "accuracy" in results["summary_table"].columns[1].lower()
        assert results["total_tokens"] > 0


def test_evaluate_grammar_checker():
    csv_path = "data/grammar_evaluation.csv"
    if os.path.exists(csv_path):
        results = evaluate_grammar_checker(csv_path)
        assert results["precision"] > 0
        assert results["recall"] > 0
        assert results["f1_score"] > 0
        assert results["clean_pass_rate"] > 0
