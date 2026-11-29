"""
GrammAI - Sentence and Text Analysis Module
Computes linguistic statistics, readability metrics, POS category counts,
and generates educational data visualizations using Matplotlib.
"""

import io
import re
from typing import Dict, Any, List, Optional
import matplotlib
matplotlib.use("Agg")  # Non-interactive backend safe for server/Streamlit
import matplotlib.pyplot as plt

from src.preprocessing import segment_sentences, tokenize_words
from src.pos_tagger import tag_parts_of_speech, POS_METADATA


def count_syllables(word: str) -> int:
    """
    Estimates syllable count of an English word using phonetic heuristic.
    """
    word = word.lower()
    if len(word) <= 3:
        return 1
    # Remove common trailing non-syllabic 'e'
    if word.endswith('e') and not word.endswith('le'):
        word = word[:-1]
    vowel_groups = re.findall(r'[aeiouy]+', word)
    count = len(vowel_groups)
    return max(1, count)


def compute_readability_metrics(total_words: int, total_sentences: int, total_syllables: int) -> Dict[str, Any]:
    """
    Computes standard academic readability indices:
    - Flesch Reading Ease (0-100 scale: higher is easier)
    - Flesch-Kincaid Grade Level (corresponds to US school grade)
    """
    if total_words == 0 or total_sentences == 0:
        return {
            "flesch_reading_ease": 0.0,
            "reading_ease_label": "N/A",
            "flesch_kincaid_grade": 0.0,
            "grade_level_label": "N/A"
        }

    asl = total_words / total_sentences  # Average Sentence Length
    asw = total_syllables / total_words  # Average Syllables per Word

    # Flesch Reading Ease formula
    fre = 206.835 - (1.015 * asl) - (84.6 * asw)
    fre = round(max(0.0, min(100.0, fre)), 1)

    # Flesch-Kincaid Grade Level formula
    fkgl = (0.39 * asl) + (11.8 * asw) - 15.59
    fkgl = round(max(0.0, fkgl), 1)

    # Qualitative labels
    if fre >= 90:
        fre_label = "Very Easy (5th Grade)"
    elif fre >= 80:
        fre_label = "Easy (6th Grade)"
    elif fre >= 70:
        fre_label = "Fairly Easy (7th Grade)"
    elif fre >= 60:
        fre_label = "Standard (8th - 9th Grade)"
    elif fre >= 50:
        fre_label = "Fairly Difficult (High School)"
    elif fre >= 30:
        fre_label = "Difficult (College)"
    else:
        fre_label = "Very Difficult (Academic/Professional)"

    return {
        "flesch_reading_ease": fre,
        "reading_ease_label": fre_label,
        "flesch_kincaid_grade": fkgl,
        "grade_level_label": f"Grade {fkgl}"
    }


def analyze_text(text: str) -> Dict[str, Any]:
    """
    Comprehensive text and linguistic analysis.

    Returns:
        Structured dictionary containing counts, averages, POS distributions,
        and readability metrics.
    """
    if not text or not text.strip():
        return {
            "total_words": 0,
            "total_sentences": 0,
            "total_characters": 0,
            "total_characters_no_spaces": 0,
            "avg_sentence_length": 0.0,
            "avg_word_length": 0.0,
            "noun_count": 0,
            "verb_count": 0,
            "adj_count": 0,
            "adv_count": 0,
            "pron_count": 0,
            "pos_distribution": {},
            "readability": compute_readability_metrics(0, 0, 0),
            "sentences": [],
            "tokens": []
        }

    sentences = segment_sentences(text)
    words = tokenize_words(text, keep_punctuation=False)
    tokens_tagged = tag_parts_of_speech(text)

    total_sentences = len(sentences)
    total_words = len(words)
    total_chars = len(text)
    total_chars_no_spaces = len(text.replace(" ", "").replace("\n", "").replace("\t", ""))

    avg_sentence_len = round(total_words / total_sentences, 1) if total_sentences > 0 else 0.0
    total_word_len = sum(len(w) for w in words)
    avg_word_len = round(total_word_len / total_words, 1) if total_words > 0 else 0.0

    total_syllables = sum(count_syllables(w) for w in words)
    readability = compute_readability_metrics(total_words, total_sentences, total_syllables)

    # Compute POS distributions
    pos_distribution: Dict[str, int] = {}
    for t in tokens_tagged:
        tag = t["pos"]
        pos_distribution[tag] = pos_distribution.get(tag, 0) + 1

    noun_count = pos_distribution.get("NOUN", 0) + pos_distribution.get("PROPN", 0)
    verb_count = pos_distribution.get("VERB", 0) + pos_distribution.get("AUX", 0)
    adj_count = pos_distribution.get("ADJ", 0)
    adv_count = pos_distribution.get("ADV", 0)
    pron_count = pos_distribution.get("PRON", 0)

    return {
        "total_words": total_words,
        "total_sentences": total_sentences,
        "total_characters": total_chars,
        "total_characters_no_spaces": total_chars_no_spaces,
        "avg_sentence_length": avg_sentence_len,
        "avg_word_length": avg_word_len,
        "noun_count": noun_count,
        "verb_count": verb_count,
        "adj_count": adj_count,
        "adv_count": adv_count,
        "pron_count": pron_count,
        "pos_distribution": pos_distribution,
        "readability": readability,
        "sentences": sentences,
        "tokens": tokens_tagged
    }


def generate_pos_pie_chart(pos_dist: Dict[str, int]) -> plt.Figure:
    """
    Creates a Matplotlib Pie Chart representing POS distribution (Dark Mode styled).
    """
    fig, ax = plt.subplots(figsize=(6, 5), dpi=100)
    fig.patch.set_facecolor('#0F172A')
    ax.set_facecolor('#0F172A')

    # Filter out punctuation and rare tags for cleaner chart
    display_dist = {k: v for k, v in pos_dist.items() if k != "PUNCT" and v > 0}
    if not display_dist:
        display_dist = {"No Data": 1}

    labels = []
    sizes = []
    colors = []

    for tag, count in display_dist.items():
        meta = POS_METADATA.get(tag, {"name": tag, "color": "#757575"})
        labels.append(f"{tag} ({meta['name']})")
        sizes.append(count)
        colors.append(meta["color"])

    wedges, texts, autotexts = ax.pie(
        sizes,
        labels=labels,
        autopct='%1.1f%%',
        startangle=140,
        colors=colors,
        textprops=dict(color="#E2E8F0", fontsize=9)
    )
    for at in autotexts:
        at.set_color('#FFFFFF')
        at.set_fontsize(8)
        at.set_weight('bold')

    ax.axis('equal')
    ax.set_title("Part-of-Speech Distribution", fontsize=12, pad=12, weight='bold', color="#F8FAFC")
    plt.tight_layout()
    return fig


def generate_category_bar_chart(analysis: Dict[str, Any]) -> plt.Figure:
    """
    Creates a Matplotlib Bar Chart comparing major grammatical categories (Dark Mode styled).
    """
    fig, ax = plt.subplots(figsize=(7, 4.5), dpi=100)
    fig.patch.set_facecolor('#0F172A')
    ax.set_facecolor('#0F172A')

    categories = ['Nouns', 'Verbs', 'Adjectives', 'Adverbs', 'Pronouns']
    counts = [
        analysis.get("noun_count", 0),
        analysis.get("verb_count", 0),
        analysis.get("adj_count", 0),
        analysis.get("adv_count", 0),
        analysis.get("pron_count", 0)
    ]
    colors = ['#38BDF8', '#4ADE80', '#C084FC', '#FB923C', '#2DD4BF']

    bars = ax.bar(categories, counts, color=colors, width=0.55, edgecolor='#334155', linewidth=0.8)

    # Add count labels on top of bars
    for bar in bars:
        height = bar.get_height()
        ax.annotate(
            f'{height}',
            xy=(bar.get_x() + bar.get_width() / 2, height),
            xytext=(0, 3),
            textcoords="offset points",
            ha='center', va='bottom', fontsize=10, weight='bold', color='#F8FAFC'
        )

    ax.set_ylabel("Frequency", fontsize=11, color='#E2E8F0')
    ax.set_title("Major Grammatical Category Frequency", fontsize=12, pad=12, weight='bold', color='#F8FAFC')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color('#334155')
    ax.spines['bottom'].set_color('#334155')
    ax.tick_params(colors='#94A3B8')
    ax.grid(axis='y', linestyle='--', alpha=0.2, color='#94A3B8')
    plt.tight_layout()
    return fig
