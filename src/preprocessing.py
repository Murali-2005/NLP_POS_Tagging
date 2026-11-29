"""
GrammAI - Preprocessing Module
Handles text normalization, sentence segmentation, tokenization,
lemmatization, and stopword identification.
"""

import re
from typing import List, Dict, Any, Tuple


# Standard English stop words list (works independently of NLTK/spaCy download status)
DEFAULT_STOPWORDS = {
    "a", "about", "above", "after", "again", "against", "all", "am", "an", "and",
    "any", "are", "aren't", "as", "at", "be", "because", "been", "before", "being",
    "below", "between", "both", "but", "by", "can't", "cannot", "could", "couldn't",
    "did", "didn't", "do", "does", "doesn't", "doing", "don't", "down", "during",
    "each", "few", "for", "from", "further", "had", "hadn't", "has", "hasn't",
    "have", "haven't", "having", "he", "he'd", "he'll", "he's", "her", "here",
    "here's", "hers", "herself", "him", "himself", "his", "how", "how's", "i",
    "i'd", "i'll", "i'm", "i've", "if", "in", "into", "is", "isn't", "it", "it's",
    "its", "itself", "let's", "me", "more", "most", "mustn't", "my", "myself",
    "no", "nor", "not", "of", "off", "on", "once", "only", "or", "other", "ought",
    "our", "ours", "ourselves", "out", "over", "own", "same", "shan't", "she",
    "she'd", "she'll", "she's", "should", "shouldn't", "so", "some", "such",
    "than", "that", "that's", "the", "their", "theirs", "them", "themselves",
    "then", "there", "there's", "these", "they", "they'd", "they'll", "they're",
    "they've", "this", "those", "through", "to", "too", "under", "until", "up",
    "very", "was", "wasn't", "we", "we'd", "we'll", "we're", "we've", "were",
    "weren't", "what", "what's", "when", "when's", "where", "where's", "which",
    "while", "who", "who's", "whom", "why", "why's", "with", "won't", "would",
    "wouldn't", "you", "you'd", "you'll", "you're", "you've", "your", "yours",
    "yourself", "yourselves"
}


def normalize_whitespace(text: str) -> str:
    """
    Normalizes excessive whitespace while preserving single paragraph and sentence spacing.
    """
    if not text:
        return ""
    # Replace multiple spaces/tabs with single space
    lines = text.splitlines()
    cleaned_lines = [re.sub(r"[ \t]+", " ", line).strip() for line in lines]
    # Rejoin lines, preserving at most two consecutive newlines
    result = "\n".join(cleaned_lines)
    result = re.sub(r"\n{3,}", "\n\n", result)
    return result.strip()


def segment_sentences(text: str) -> List[str]:
    """
    Segments input text into distinct sentences.
    Preserves original casing and punctuation, handling abbreviations like Dr., Mr., etc.
    Compatible with Python 3.10 through 3.14+.
    """
    if not text or not text.strip():
        return []
    
    cleaned = normalize_whitespace(text)
    # Split on whitespace following terminal punctuation (. ! ?)
    # Uses fixed-width lookbehind (?<=[.!?]) for universal compatibility across Python versions
    raw_parts = re.split(r'(?<=[.!?])\s+(?=[A-Z0-9"\'\(\[])', cleaned)
    
    # Re-merge abbreviation false splits (e.g., "Dr.", "Mr.", "e.g.")
    abbreviations = {"mr.", "mrs.", "ms.", "dr.", "prof.", "sr.", "jr.", "vs.", "etc.", "e.g.", "i.e."}
    merged = []
    buffer = ""
    
    for part in raw_parts:
        if not part.strip():
            continue
        if buffer:
            buffer += " " + part.strip()
        else:
            buffer = part.strip()
            
        last_word = buffer.split()[-1].lower() if buffer.split() else ""
        if last_word not in abbreviations:
            merged.append(buffer)
            buffer = ""
            
    if buffer:
        if merged:
            merged[-1] += " " + buffer
        else:
            merged.append(buffer)
            
    return merged if merged else [cleaned]


def tokenize_words(text: str, keep_punctuation: bool = True) -> List[str]:
    """
    Tokenizes text into words and punctuation tokens.
    Preserves original case.
    """
    if not text or not text.strip():
        return []
    
    if keep_punctuation:
        # Match words, contractions (e.g., don't, it's), and punctuation marks as separate tokens
        pattern = r"\b[A-Za-z0-9]+(?:'[A-Za-z]+)?\b|[^\w\s]"
        tokens = re.findall(pattern, text)
    else:
        # Match only word tokens
        pattern = r"\b[A-Za-z0-9]+(?:'[A-Za-z]+)?\b"
        tokens = re.findall(pattern, text)
        
    return tokens


def is_stopword(word: str) -> bool:
    """Checks whether a word is an English stop word."""
    return word.lower() in DEFAULT_STOPWORDS


def extract_vocabulary_stats(text: str) -> Dict[str, Any]:
    """
    Computes vocabulary statistics including token counts, unique words,
    and stopword percentages.
    """
    tokens = tokenize_words(text, keep_punctuation=False)
    if not tokens:
        return {
            "total_tokens": 0,
            "unique_tokens": 0,
            "stopwords_count": 0,
            "lexical_diversity": 0.0,
            "top_words": []
        }
    
    lower_tokens = [t.lower() for t in tokens]
    total = len(lower_tokens)
    unique = len(set(lower_tokens))
    stopwords = sum(1 for t in lower_tokens if is_stopword(t))
    lexical_diversity = round((unique / total) * 100, 2) if total > 0 else 0.0
    
    # Frequency distribution
    freq: Dict[str, int] = {}
    for t in lower_tokens:
        if not is_stopword(t):
            freq[t] = freq.get(t, 0) + 1
            
    sorted_words = sorted(freq.items(), key=lambda item: item[1], reverse=True)[:10]
    
    return {
        "total_tokens": total,
        "unique_tokens": unique,
        "stopwords_count": stopwords,
        "lexical_diversity": lexical_diversity,
        "top_words": sorted_words
    }
