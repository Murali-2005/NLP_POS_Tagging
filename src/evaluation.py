"""
GrammAI - Evaluation & Model Comparison Module
Computes empirical metrics (Accuracy, Precision, Recall, F1-score, Latency)
for POS Taggers (spaCy vs NLTK) and Grammar Error Detection.
"""

import time
import os
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Tuple
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix

from src.pos_tagger import tag_with_spacy, tag_with_nltk
from src.grammar_checker import check_grammar


def evaluate_pos_taggers(evaluation_csv_path: str) -> Dict[str, Any]:
    """
    Evaluates spaCy and NLTK POS taggers on the gold-annotated POS dataset.
    Returns empirical accuracy, precision, recall, F1, latency, and confusion matrix.
    """
    if not os.path.exists(evaluation_csv_path):
        raise FileNotFoundError(f"POS evaluation dataset not found at: {evaluation_csv_path}")

    df = pd.read_csv(evaluation_csv_path)
    required_cols = {"sentence_id", "sentence", "token", "gold_pos"}
    if not required_cols.issubset(set(df.columns)):
        raise ValueError(f"CSV must contain columns: {required_cols}")

    # Group by sentence to preserve linguistic context during tagging
    grouped = df.groupby(["sentence_id", "sentence"])

    gold_labels = []
    spacy_pred_labels = []
    nltk_pred_labels = []

    # 1. Benchmark spaCy
    t0_spacy = time.perf_counter()
    for (s_id, sent_text), group in grouped:
        spacy_tags = tag_with_spacy(sent_text)
        # Create token-to-tag lookup (lowercased)
        spacy_lookup = {item["token"].lower(): item["pos"] for item in spacy_tags}

        for _, row in group.iterrows():
            tok = str(row["token"]).strip().lower()
            gold = str(row["gold_pos"]).strip()
            pred = spacy_lookup.get(tok, "X")
            gold_labels.append(gold)
            spacy_pred_labels.append(pred)
    latency_spacy = round(time.perf_counter() - t0_spacy, 4)

    # 2. Benchmark NLTK
    t0_nltk = time.perf_counter()
    for (s_id, sent_text), group in grouped:
        nltk_tags = tag_with_nltk(sent_text)
        nltk_lookup = {item["token"].lower(): item["pos"] for item in nltk_tags}

        for _, row in group.iterrows():
            tok = str(row["token"]).strip().lower()
            pred = nltk_lookup.get(tok, "X")
            nltk_pred_labels.append(pred)
    latency_nltk = round(time.perf_counter() - t0_nltk, 4)

    # Compute metrics for spaCy
    acc_spacy = accuracy_score(gold_labels, spacy_pred_labels)
    prec_spacy, rec_spacy, f1_spacy, _ = precision_recall_fscore_support(
        gold_labels, spacy_pred_labels, average="weighted", zero_division=0
    )

    # Compute metrics for NLTK
    acc_nltk = accuracy_score(gold_labels, nltk_pred_labels)
    prec_nltk, rec_nltk, f1_nltk, _ = precision_recall_fscore_support(
        gold_labels, nltk_pred_labels, average="weighted", zero_division=0
    )

    # Confusion matrix labels
    unique_labels = sorted(list(set(gold_labels)))
    cm_spacy = confusion_matrix(gold_labels, spacy_pred_labels, labels=unique_labels)
    cm_nltk = confusion_matrix(gold_labels, nltk_pred_labels, labels=unique_labels)

    comparison_df = pd.DataFrame([
        {
            "Model": "spaCy (en_core_web_sm)",
            "Accuracy": round(acc_spacy * 100, 2),
            "Precision (Weighted)": round(prec_spacy * 100, 2),
            "Recall (Weighted)": round(rec_spacy * 100, 2),
            "F1-Score (Weighted)": round(f1_spacy * 100, 2),
            "Latency (sec)": latency_spacy,
            "Total Tokens Evaluated": len(gold_labels)
        },
        {
            "Model": "NLTK (Perceptron Tagger)",
            "Accuracy": round(acc_nltk * 100, 2),
            "Precision (Weighted)": round(prec_nltk * 100, 2),
            "Recall (Weighted)": round(rec_nltk * 100, 2),
            "F1-Score (Weighted)": round(f1_nltk * 100, 2),
            "Latency (sec)": latency_nltk,
            "Total Tokens Evaluated": len(gold_labels)
        }
    ])

    return {
        "summary_table": comparison_df,
        "classes": unique_labels,
        "confusion_matrix_spacy": cm_spacy,
        "confusion_matrix_nltk": cm_nltk,
        "total_tokens": len(gold_labels),
        "total_sentences": len(grouped)
    }


def evaluate_grammar_checker(evaluation_csv_path: str) -> Dict[str, Any]:
    """
    Evaluates the grammar checking engine on the curated grammar dataset.
    Computes Error Detection Precision, Recall, F1, and Correction Accuracy.
    """
    if not os.path.exists(evaluation_csv_path):
        raise FileNotFoundError(f"Grammar evaluation dataset not found at: {evaluation_csv_path}")

    df = pd.read_csv(evaluation_csv_path)
    required_cols = {"sentence_id", "original_sentence", "expected_corrected", "is_correct", "error_category"}
    if not required_cols.issubset(set(df.columns)):
        raise ValueError(f"CSV must contain columns: {required_cols}")

    tp = 0  # True Positive: Has error, and error was detected
    fp = 0  # False Positive: Correct sentence, but error was falsely flagged
    tn = 0  # True Negative: Correct sentence, and 0 errors flagged
    fn = 0  # False Negative: Has error, but 0 errors detected

    exact_correction_matches = 0
    total_error_sentences = 0
    total_correct_sentences = 0

    category_stats: Dict[str, Dict[str, int]] = {}

    t0 = time.perf_counter()

    for _, row in df.iterrows():
        orig = str(row["original_sentence"]).strip()
        expected = str(row["expected_corrected"]).strip()
        is_clean = str(row["is_correct"]).strip().lower() in ("true", "1", "yes")
        cat = str(row["error_category"]).strip()

        res = check_grammar(orig)
        detected_errors = res.get("errors", [])
        has_flagged_error = len(detected_errors) > 0
        actual_corrected = res.get("corrected_text", orig).strip()

        if is_clean:
            total_correct_sentences += 1
            if has_flagged_error:
                fp += 1
            else:
                tn += 1
        else:
            total_error_sentences += 1
            if cat not in category_stats:
                category_stats[cat] = {"total": 0, "detected": 0, "correctly_fixed": 0}
            category_stats[cat]["total"] += 1

            if has_flagged_error:
                tp += 1
                category_stats[cat]["detected"] += 1
                # Check if correction fixed the error
                if actual_corrected.lower() == expected.lower() or any(
                    err.get("suggestion", "").lower() in expected.lower() for err in detected_errors
                ):
                    exact_correction_matches += 1
                    category_stats[cat]["correctly_fixed"] += 1
            else:
                fn += 1

    latency = round(time.perf_counter() - t0, 3)

    # Compute classification metrics
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (2 * precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0
    clean_pass_rate = (tn / total_correct_sentences * 100) if total_correct_sentences > 0 else 0.0
    correction_acc = (exact_correction_matches / total_error_sentences * 100) if total_error_sentences > 0 else 0.0

    # Build category breakdown table
    cat_rows = []
    for cat_name, stats in category_stats.items():
        tot = stats["total"]
        det = stats["detected"]
        fix = stats["correctly_fixed"]
        det_rate = round((det / tot) * 100, 1) if tot > 0 else 0.0
        fix_rate = round((fix / tot) * 100, 1) if tot > 0 else 0.0
        cat_rows.append({
            "Error Category": cat_name,
            "Total Cases": tot,
            "Detected": det,
            "Detection Rate (%)": det_rate,
            "Correctly Fixed": fix,
            "Correction Rate (%)": fix_rate
        })

    cat_df = pd.DataFrame(cat_rows)

    metrics_df = pd.DataFrame([
        {"Metric": "Error Detection Precision", "Value": f"{round(precision * 100, 2)}%", "Description": "Proportion of flagged errors that were actual errors (low false alarm rate)"},
        {"Metric": "Error Detection Recall", "Value": f"{round(recall * 100, 2)}%", "Description": "Proportion of actual errors successfully detected by the system"},
        {"Metric": "Error Detection F1-Score", "Value": f"{round(f1 * 100, 2)}%", "Description": "Harmonic mean of detection precision and recall"},
        {"Metric": "Correction Accuracy", "Value": f"{round(correction_acc, 2)}%", "Description": "Proportion of erroneous sentences where suggested correction matched gold standard"},
        {"Metric": "Clean Sentence Specificity", "Value": f"{round(clean_pass_rate, 2)}%", "Description": "Accuracy on grammatically correct sentences without false positive flags"},
        {"Metric": "Total Evaluation Samples", "Value": str(len(df)), "Description": f"{total_error_sentences} erroneous sentences + {total_correct_sentences} clean sentences"},
        {"Metric": "Total Benchmark Latency", "Value": f"{latency} seconds", "Description": f"Average {round((latency / len(df)) * 1000, 1)} ms per sentence"}
    ])

    return {
        "metrics_table": metrics_df,
        "category_breakdown": cat_df,
        "tp": tp, "fp": fp, "tn": tn, "fn": fn,
        "precision": round(precision * 100, 2),
        "recall": round(recall * 100, 2),
        "f1_score": round(f1 * 100, 2),
        "correction_accuracy": round(correction_acc, 2),
        "clean_pass_rate": round(clean_pass_rate, 2),
        "latency": latency
    }
