"""
Tests for GrammAI POS Tagger Module
"""

import pytest
from src.pos_tagger import tag_parts_of_speech, get_pos_description, get_pos_color, render_html_badges


def test_tag_parts_of_speech_basic():
    sentence = "The intelligent student completed the assignment quickly."
    tokens = tag_parts_of_speech(sentence)
    
    assert len(tokens) == 8
    token_texts = [t["token"] for t in tokens]
    assert token_texts == ["The", "intelligent", "student", "completed", "the", "assignment", "quickly", "."]
    
    tags = {t["token"]: t["pos"] for t in tokens}
    assert tags["The"] == "DET"
    assert tags["student"] == "NOUN"
    assert tags["quickly"] == "ADV"
    assert tags["."] == "PUNCT"


def test_tag_empty_text():
    assert tag_parts_of_speech("") == []
    assert tag_parts_of_speech("   ") == []


def test_pos_metadata_helpers():
    desc = get_pos_description("NOUN")
    assert "Noun" in desc
    
    colors = get_pos_color("VERB")
    assert "text" in colors
    assert "bg" in colors


def test_render_html_badges():
    tokens = [
        {"token": "She", "pos": "PRON", "lemma": "she", "dep": "nsubj", "description": "Pronoun"},
        {"token": "runs", "pos": "VERB", "lemma": "run", "dep": "ROOT", "description": "Verb"}
    ]
    html = render_html_badges(tokens)
    assert "<span" in html
    assert "She" in html
    assert "PRON" in html
    assert "runs" in html
    assert "VERB" in html
