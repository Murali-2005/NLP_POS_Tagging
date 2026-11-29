"""
GrammAI - Part-of-Speech (POS) Tagger Module
Supports spaCy and NLTK engines with Universal POS tags,
human-readable descriptions, lemmatization, and morphological features.
"""

import logging
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)

# Universal POS Tagset Descriptions & Color Coding
POS_METADATA = {
    "NOUN": {
        "name": "Noun",
        "description": "Person, place, thing, or abstract idea (e.g., 'student', 'college', 'assignment')",
        "color": "#1f77b4",  # Blue
        "bg_color": "#e3f2fd"
    },
    "PROPN": {
        "name": "Proper Noun",
        "description": "Name of a specific person, place, or entity (e.g., 'London', 'Google', 'John')",
        "color": "#0d47a1",  # Dark Blue
        "bg_color": "#bbdefb"
    },
    "VERB": {
        "name": "Verb",
        "description": "Action, occurrence, or state of being (e.g., 'go', 'write', 'completed')",
        "color": "#2e7d32",  # Green
        "bg_color": "#e8f5e9"
    },
    "AUX": {
        "name": "Auxiliary Verb",
        "description": "Helping verb accompanying a main verb (e.g., 'is', 'has', 'will', 'do')",
        "color": "#388e3c",  # Medium Green
        "bg_color": "#c8e6c9"
    },
    "ADJ": {
        "name": "Adjective",
        "description": "Modifies or describes a noun or pronoun (e.g., 'intelligent', 'good', 'quick')",
        "color": "#7b1fa2",  # Purple
        "bg_color": "#f3e5f5"
    },
    "ADV": {
        "name": "Adverb",
        "description": "Modifies a verb, adjective, or other adverb (e.g., 'quickly', 'very', 'well')",
        "color": "#e65100",  # Dark Orange
        "bg_color": "#fff3e0"
    },
    "PRON": {
        "name": "Pronoun",
        "description": "Substitutes for a noun or noun phrase (e.g., 'She', 'They', 'it', 'who')",
        "color": "#00838f",  # Teal
        "bg_color": "#e0f7fa"
    },
    "DET": {
        "name": "Determiner",
        "description": "Specifies or introduces a noun (e.g., 'the', 'a', 'an', 'this', 'every')",
        "color": "#c2185b",  # Pink
        "bg_color": "#fce4ec"
    },
    "ADP": {
        "name": "Adposition / Preposition",
        "description": "Expresses spatial, temporal, or logical relations (e.g., 'in', 'to', 'for', 'with')",
        "color": "#455a64",  # Blue Grey
        "bg_color": "#eceff1"
    },
    "CCONJ": {
        "name": "Coordinating Conjunction",
        "description": "Connects grammatically equal words or clauses (e.g., 'and', 'but', 'or')",
        "color": "#f57f17",  # Amber
        "bg_color": "#fffde7"
    },
    "SCONJ": {
        "name": "Subordinating Conjunction",
        "description": "Introduces a dependent subordinate clause (e.g., 'because', 'although', 'if')",
        "color": "#afb42b",  # Lime
        "bg_color": "#f9fbe7"
    },
    "NUM": {
        "name": "Numeral",
        "description": "Number or numeric quantity (e.g., 'one', 'two', '100', 'first')",
        "color": "#5d4037",  # Brown
        "bg_color": "#efebe9"
    },
    "PART": {
        "name": "Particle",
        "description": "Grammatical marker (e.g., possessive \"'s\", negative 'not', infinitive 'to')",
        "color": "#616161",  # Grey
        "bg_color": "#eeeeee"
    },
    "PUNCT": {
        "name": "Punctuation",
        "description": "Punctuation mark separating sentences and clauses (e.g., '.', ',', '!', '?')",
        "color": "#9e9e9e",  # Light Grey
        "bg_color": "#f5f5f5"
    },
    "INTJ": {
        "name": "Interjection",
        "description": "Exclamation expressing emotion (e.g., 'oh', 'wow', 'hello', 'oops')",
        "color": "#d81b60",  # Magenta
        "bg_color": "#f8bbd0"
    },
    "SYM": {
        "name": "Symbol",
        "description": "Mathematical or typographical symbol (e.g., '$', '%', '+', '=')",
        "color": "#546e7a",
        "bg_color": "#cfd8dc"
    },
    "X": {
        "name": "Other / Foreign",
        "description": "Unclassified, foreign, or idiosyncratic token",
        "color": "#757575",
        "bg_color": "#e0e0e0"
    }
}

# Penn Treebank to Universal POS Tag mapping for NLTK
PENN_TO_UNIVERSAL = {
    "NN": "NOUN", "NNS": "NOUN", "NNP": "PROPN", "NNPS": "PROPN",
    "VB": "VERB", "VBD": "VERB", "VBG": "VERB", "VBN": "VERB",
    "VBP": "VERB", "VBZ": "VERB", "MD": "AUX",
    "JJ": "ADJ", "JJR": "ADJ", "JJS": "ADJ",
    "RB": "ADV", "RBR": "ADV", "RBS": "ADV", "WRB": "ADV",
    "PRP": "PRON", "PRP$": "PRON", "WP": "PRON", "WP$": "PRON",
    "DT": "DET", "PDT": "DET", "WDT": "DET",
    "IN": "ADP",
    "CC": "CCONJ",
    "CD": "NUM",
    "POS": "PART", "RP": "PART", "TO": "PART",
    "UH": "INTJ",
    ".": "PUNCT", ",": "PUNCT", ":": "PUNCT", ";": "PUNCT",
    "(": "PUNCT", ")": "PUNCT", "\"": "PUNCT", "'": "PUNCT", "``": "PUNCT", "''": "PUNCT",
    "$": "SYM", "#": "SYM"
}


# Singleton lazy loaders
_SPACY_NLP = None
_SPACY_LOAD_FAILED = False


def get_spacy_nlp():
    """
    Loads or returns the cached spaCy English model ('en_core_web_sm').
    Gracefully handles installation instructions if missing.
    """
    global _SPACY_NLP, _SPACY_LOAD_FAILED
    if _SPACY_NLP is not None:
        return _SPACY_NLP
    if _SPACY_LOAD_FAILED:
        return None

    try:
        import spacy
        try:
            _SPACY_NLP = spacy.load("en_core_web_sm")
            return _SPACY_NLP
        except OSError:
            # Model not yet downloaded; try blank english as minimal fallback
            logger.warning("en_core_web_sm not found, falling back to spacy.blank('en')")
            try:
                _SPACY_NLP = spacy.blank("en")
                return _SPACY_NLP
            except Exception:
                _SPACY_LOAD_FAILED = True
                return None
    except ImportError:
        _SPACY_LOAD_FAILED = True
        return None


def get_pos_description(pos_tag: str) -> str:
    """Returns human-readable description for a POS tag."""
    metadata = POS_METADATA.get(pos_tag, POS_METADATA["X"])
    return metadata["name"] + " – " + metadata["description"]


def get_pos_color(pos_tag: str) -> Dict[str, str]:
    """Returns color styling for rendering a POS tag."""
    metadata = POS_METADATA.get(pos_tag, POS_METADATA["X"])
    return {
        "text": metadata["color"],
        "bg": metadata["bg_color"],
        "name": metadata["name"]
    }


def tag_with_spacy(text: str) -> List[Dict[str, Any]]:
    """
    Processes text with spaCy to extract tokens, universal POS tags,
    lemmas, detailed tags, dependencies, and morphological analysis.
    """
    nlp = get_spacy_nlp()
    results = []

    if nlp is not None and nlp.has_pipe("tagger"):
        doc = nlp(text)
        for token in doc:
            if token.is_space:
                continue
            pos = token.pos_ or "X"
            morph = str(token.morph) if token.morph else "None"
            results.append({
                "token": token.text,
                "lemma": token.lemma_,
                "pos": pos,
                "tag": token.tag_,
                "dep": token.dep_,
                "morphology": morph,
                "description": get_pos_description(pos),
                "is_stop": token.is_stop
            })
    else:
        # Fallback to rule-based POS tagger if spaCy model is unavailable
        results = tag_with_fallback_rules(text)

    return results


def tag_with_nltk(text: str) -> List[Dict[str, Any]]:
    """
    Processes text with NLTK POS tagger and converts Penn Treebank tags
    to Universal POS tags.
    """
    try:
        import nltk
        from nltk.tokenize import word_tokenize
        from nltk import pos_tag
        from nltk.stem import WordNetLemmatizer

        # Try tokenizing and tagging
        tokens = word_tokenize(text)
        tagged = pos_tag(tokens)
        lemmatizer = WordNetLemmatizer()

        results = []
        for word, penn_tag in tagged:
            univ_pos = PENN_TO_UNIVERSAL.get(penn_tag, "X")
            try:
                lemma = lemmatizer.lemmatize(word.lower())
            except Exception:
                lemma = word.lower()

            results.append({
                "token": word,
                "lemma": lemma,
                "pos": univ_pos,
                "tag": penn_tag,
                "dep": "N/A",
                "morphology": f"Penn={penn_tag}",
                "description": get_pos_description(univ_pos),
                "is_stop": False
            })
        return results
    except Exception as e:
        logger.warning(f"NLTK POS tagging error: {e}. Falling back to rule-based tagger.")
        return tag_with_fallback_rules(text)


def tag_with_fallback_rules(text: str) -> List[Dict[str, Any]]:
    """
    Deterministic rule-based POS tagger fallback.
    Ensures zero crashes even in bare environments.
    """
    from src.preprocessing import tokenize_words, is_stopword

    tokens = tokenize_words(text, keep_punctuation=True)
    results = []

    pronouns = {"i", "you", "he", "she", "it", "we", "they", "me", "him", "her", "us", "them", "my", "your", "his", "their", "our"}
    determiners = {"the", "a", "an", "this", "that", "these", "those", "every", "each", "some", "any"}
    prepositions = {"in", "on", "at", "to", "for", "with", "by", "from", "about", "into", "over", "after"}
    conjunctions = {"and", "but", "or", "nor", "so", "yet", "because", "although"}
    auxiliaries = {"is", "am", "are", "was", "were", "be", "being", "been", "has", "have", "had", "do", "does", "did", "can", "could", "will", "would", "shall", "should", "may", "might", "must"}

    for token in tokens:
        low = token.lower()
        if token in {".", ",", "!", "?", ";", ":", "-", "(", ")", "\"", "'"}:
            pos = "PUNCT"
            lemma = token
        elif low in pronouns:
            pos = "PRON"
            lemma = low
        elif low in determiners:
            pos = "DET"
            lemma = low
        elif low in auxiliaries:
            pos = "AUX"
            lemma = "be" if low in {"is", "am", "are", "was", "were"} else ("have" if low in {"has", "have", "had"} else low)
        elif low in prepositions:
            pos = "ADP"
            lemma = low
        elif low in conjunctions:
            pos = "CCONJ"
            lemma = low
        elif token.isdigit():
            pos = "NUM"
            lemma = token
        elif low.endswith("ly") and len(low) > 3:
            pos = "ADV"
            lemma = low[:-2] if low.endswith("ly") else low
        elif low.endswith(("ing", "ed")):
            pos = "VERB"
            lemma = low[:-3] if low.endswith("ing") else low[:-2]
        elif low.endswith(("ful", "ous", "able", "ive", "al", "ic", "ent", "ant")):
            pos = "ADJ"
            lemma = low
        elif token[0].isupper() and results:
            pos = "PROPN"
            lemma = token
        else:
            pos = "NOUN"
            lemma = low

        results.append({
            "token": token,
            "lemma": lemma,
            "pos": pos,
            "tag": pos,
            "dep": "ROOT" if pos == "VERB" else "dep",
            "morphology": "Estimated",
            "description": get_pos_description(pos),
            "is_stop": is_stopword(token)
        })

    return results


def tag_parts_of_speech(text: str, engine: str = "spacy") -> List[Dict[str, Any]]:
    """
    Unified entry point for Part-of-Speech tagging.
    Args:
        text: Sentence or paragraph to analyze.
        engine: 'spacy' (default) or 'nltk'.
    Returns:
        Structured list of token dictionaries.
    """
    if not text or not text.strip():
        return []

    if engine.lower() == "nltk":
        return tag_with_nltk(text)
    return tag_with_spacy(text)


def render_html_badges(tokens: List[Dict[str, Any]]) -> str:
    """
    Generates rich HTML visualization with color-coded POS badges
    suitable for embedding directly in Streamlit markdown.
    """
    if not tokens:
        return "<p>No tokens to display.</p>"

    html_parts = [
        '<div style="line-height: 2.8; font-family: -apple-system, BlinkMacSystemFont, Segoe UI, Roboto, sans-serif;">'
    ]

    for item in tokens:
        word = item["token"]
        pos = item["pos"]
        meta = POS_METADATA.get(pos, POS_METADATA["X"])
        text_color = meta["color"]
        bg_color = meta["bg_color"]

        badge = (
            f'<span style="display: inline-block; margin: 4px 6px; padding: 4px 10px; '
            f'background-color: #1E293B; border: 1px solid {text_color}80; '
            f'border-radius: 6px; font-size: 14px; box-shadow: 0 2px 4px rgba(0,0,0,0.2);">'
            f'<strong style="color: #F8FAFC;">{word}</strong> '
            f'<span style="background-color: {text_color}; color: #FFFFFF; padding: 2px 6px; '
            f'border-radius: 4px; font-size: 11px; font-weight: 700; margin-left: 4px;" '
            f'title="{meta["name"]}: {meta["description"]}">{pos}</span>'
            f'</span>'
        )
        html_parts.append(badge)

    html_parts.append('</div>')
    return "".join(html_parts)
