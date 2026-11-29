"""
GrammAI - Utility Functions
Provides text diff visualizers, sample sentence loaders, and environment diagnostics.
"""

import os
import difflib
import pandas as pd
from typing import List, Dict, Any, Tuple


def get_side_by_side_diff(original: str, corrected: str) -> str:
    """
    Generates word-level HTML comparison with color-coded additions (green)
    and deletions (red strike-through).
    """
    if not original and not corrected:
        return ""
    if original == corrected:
        return f'<div style="padding: 12px; background-color: rgba(34, 197, 94, 0.15); border: 1px solid #22C55E; border-radius: 6px; color: #86EFAC;"><strong>Perfect Match!</strong> No errors found. The original text is already grammatically sound.</div>'

    orig_words = original.split()
    corr_words = corrected.split()

    matcher = difflib.SequenceMatcher(None, orig_words, corr_words)
    diff_html = []

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == 'equal':
            diff_html.append(f'<span style="color: #E2E8F0;">{" ".join(orig_words[i1:i2])}</span>')
        elif tag == 'delete':
            deleted = " ".join(orig_words[i1:i2])
            diff_html.append(f'<span style="background-color: rgba(239, 68, 68, 0.25); color: #FCA5A5; text-decoration: line-through; padding: 2px 6px; border-radius: 4px; border: 1px solid rgba(239, 68, 68, 0.4); margin: 0 2px;">{deleted}</span>')
        elif tag == 'insert':
            inserted = " ".join(corr_words[j1:j2])
            diff_html.append(f'<span style="background-color: rgba(34, 197, 94, 0.25); color: #86EFAC; font-weight: 600; padding: 2px 6px; border-radius: 4px; border: 1px solid rgba(34, 197, 94, 0.4); margin: 0 2px;">{inserted}</span>')
        elif tag == 'replace':
            deleted = " ".join(orig_words[i1:i2])
            inserted = " ".join(corr_words[j1:j2])
            diff_html.append(f'<span style="background-color: rgba(239, 68, 68, 0.25); color: #FCA5A5; text-decoration: line-through; padding: 2px 6px; border-radius: 4px; border: 1px solid rgba(239, 68, 68, 0.4); margin: 0 2px;">{deleted}</span>')
            diff_html.append(f'<span style="background-color: rgba(34, 197, 94, 0.25); color: #86EFAC; font-weight: 600; padding: 2px 6px; border-radius: 4px; border: 1px solid rgba(34, 197, 94, 0.4); margin: 0 2px;">{inserted}</span>')

    return f'<div style="line-height: 2.3; font-size: 15px; padding: 16px; background-color: #1E293B; border: 1px solid #334155; border-radius: 8px;">{" ".join(diff_html)}</div>'


def load_sample_sentences(csv_path: str = "data/sample_sentences.csv") -> List[Dict[str, str]]:
    """
    Loads sample sentences for quick user demonstration.
    Falls back to built-in curated list if CSV is unavailable.
    """
    if os.path.exists(csv_path):
        try:
            df = pd.read_csv(csv_path)
            return df.to_dict(orient="records")
        except Exception:
            pass

    return [
        {
            "category": "Subject-Verb Agreement",
            "sentence": "She go to college every day. They is playing cricket."
        },
        {
            "category": "Part-of-Speech Showcase",
            "sentence": "The intelligent student completed the assignment quickly."
        },
        {
            "category": "Tense & Verb Form",
            "sentence": "He did wrote a long letter yesterday, but she has went home."
        },
        {
            "category": "Article Usage",
            "sentence": "I bought a apple and an new laptop from the store."
        },
        {
            "category": "Preposition & Confused Words",
            "sentence": "Their is no doubt that success depend of hard work."
        },
        {
            "category": "Clean Grammatical Sentence",
            "sentence": "Natural language processing enables computers to understand human language effectively."
        }
    ]


def check_system_diagnostics() -> Dict[str, Any]:
    """
    Runs diagnostic checks on installed NLP libraries and models.
    """
    diag = {}

    # spaCy check
    try:
        import spacy
        diag["spacy_installed"] = True
        diag["spacy_version"] = spacy.__version__
        try:
            spacy.load("en_core_web_sm")
            diag["spacy_model_ready"] = True
        except Exception:
            diag["spacy_model_ready"] = False
    except ImportError:
        diag["spacy_installed"] = False
        diag["spacy_version"] = "Not Installed"
        diag["spacy_model_ready"] = False

    # LanguageTool check
    try:
        import language_tool_python
        diag["languagetool_installed"] = True
        diag["languagetool_version"] = getattr(language_tool_python, "__version__", "Installed")
    except ImportError:
        diag["languagetool_installed"] = False
        diag["languagetool_version"] = "Not Installed"

    # NLTK check
    try:
        import nltk
        diag["nltk_installed"] = True
        diag["nltk_version"] = nltk.__version__
    except ImportError:
        diag["nltk_installed"] = False
        diag["nltk_version"] = "Not Installed"

    return diag
