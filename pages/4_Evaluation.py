"""
GrammAI - Page 4: Evaluation and Model Comparison
Direct Empirical Benchmarking Interface
"""

import os
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from src.evaluation import evaluate_pos_taggers, evaluate_grammar_checker

st.set_page_config(page_title="Evaluation - GrammAI", page_icon="🔬", layout="wide")

st.markdown("# 🔬 Empirical Evaluation & Benchmarks")
st.markdown("Run quantitative benchmarks directly on the curated gold-standard evaluation datasets.")

pos_csv_path = "data/pos_evaluation.csv"
grammar_csv_path = "data/grammar_evaluation.csv"

@st.cache_data(show_spinner=False)
def run_pos_benchmark(path: str):
    return evaluate_pos_taggers(path)

@st.cache_data(show_spinner=False)
def run_grammar_benchmark(path: str):
    return evaluate_grammar_checker(path)

eval_tabs = st.tabs(["🏷️ POS Tagger Comparison (spaCy vs NLTK)", "✍️ Grammar Checker Benchmark"])

# TAB 1: POS BENCHMARK
with eval_tabs[0]:
    st.markdown("### Part-of-Speech Tagging Benchmark (`data/pos_evaluation.csv`)")

    if not os.path.exists(pos_csv_path):
        st.error(f"Dataset missing at `{pos_csv_path}`")
    else:
        col_run1, _ = st.columns([1, 4])
        with col_run1:
            recompute_pos = st.button("🔄 Run POS Benchmark", key="btn_pos_bench")

        if recompute_pos:
            st.cache_data.clear()

        with st.spinner("Evaluating POS models..."):
            pos_results = run_pos_benchmark(pos_csv_path)

        st.markdown("#### Performance Metrics")
        st.dataframe(pos_results["summary_table"], use_container_width=True, hide_index=True)
        st.caption(f"Evaluated on {pos_results['total_sentences']} sentences ({pos_results['total_tokens']} ground-truth tokens).")

        # Confusion Matrix
        st.markdown("#### spaCy Universal POS Confusion Matrix")
        classes = pos_results["classes"]
        cm = pos_results["confusion_matrix_spacy"]

        fig, ax = plt.subplots(figsize=(8, 6), dpi=100)
        fig.patch.set_facecolor('#0F172A')
        ax.set_facecolor('#0F172A')
        im = ax.imshow(cm, interpolation='nearest', cmap=plt.cm.Blues)
        cbar = ax.figure.colorbar(im, ax=ax)
        cbar.ax.yaxis.set_tick_params(color='#94A3B8')
        plt.setp(plt.getp(cbar.ax.axes, 'yticklabels'), color='#F8FAFC')
        ax.set(
            xticks=range(len(classes)),
            yticks=range(len(classes)),
            xticklabels=classes,
            yticklabels=classes,
            ylabel="True Tag",
            xlabel="Predicted Tag"
        )
        ax.set_title("spaCy Universal POS Confusion Matrix", color='#F8FAFC', fontsize=12, weight='bold')
        ax.xaxis.label.set_color('#E2E8F0')
        ax.yaxis.label.set_color('#E2E8F0')
        ax.tick_params(colors='#94A3B8')
        plt.setp(ax.get_xticklabels(), rotation=45, ha="right", rotation_mode="anchor", color='#CBD5E1')
        plt.setp(ax.get_yticklabels(), color='#CBD5E1')

        thresh = cm.max() / 2.
        for i in range(len(classes)):
            for j in range(len(classes)):
                ax.text(j, i, format(cm[i, j], 'd'),
                        ha="center", va="center",
                        color="white" if cm[i, j] > thresh else "black",
                        fontsize=8)
        fig.tight_layout()
        st.pyplot(fig, use_container_width=False)


# TAB 2: GRAMMAR BENCHMARK
with eval_tabs[1]:
    st.markdown("### Grammar Error Detection Benchmark (`data/grammar_evaluation.csv`)")

    if not os.path.exists(grammar_csv_path):
        st.error(f"Dataset missing at `{grammar_csv_path}`")
    else:
        col_run2, _ = st.columns([1, 4])
        with col_run2:
            recompute_g = st.button("🔄 Run Grammar Benchmark", key="btn_gramm_bench")

        if recompute_g:
            st.cache_data.clear()

        with st.spinner("Evaluating Grammar Checker..."):
            g_results = run_grammar_benchmark(grammar_csv_path)

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Detection Precision", f"{g_results['precision']}%")
        m2.metric("Detection Recall", f"{g_results['recall']}%")
        m3.metric("Detection F1-Score", f"{g_results['f1_score']}%")
        m4.metric("Correction Accuracy", f"{g_results['correction_accuracy']}%")

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("#### Metric Breakdown")
        st.dataframe(g_results["metrics_table"], use_container_width=True, hide_index=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("#### Category Breakdown")
        st.dataframe(g_results["category_breakdown"], use_container_width=True, hide_index=True)
