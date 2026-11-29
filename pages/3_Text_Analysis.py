"""
GrammAI - Page 3: Sentence and Text Analysis
Clean Input and Output Interface
"""

import streamlit as st
import pandas as pd
from src.text_analyzer import analyze_text, generate_pos_pie_chart, generate_category_bar_chart
from src.preprocessing import extract_vocabulary_stats
from src.utils import load_sample_sentences

st.set_page_config(page_title="Text Analysis - GrammAI", page_icon="📈", layout="wide")

st.markdown("# 📈 Text & Readability Analysis")
st.markdown("Enter text to compute sentence complexity, readability score, and grammatical category distribution.")

# Sample loader
samples = load_sample_sentences()
sample_options = ["(Custom Paragraph)"] + [f"{s['category']}: {s['sentence']}" for s in samples]
selected_sample = st.selectbox("Load sample text:", sample_options, index=0)

default_text = (
    "Natural language processing enables computers to process and understand human language. "
    "GrammAI helps students develop strong writing skills by identifying grammatical errors and syntactic patterns."
)
if selected_sample != "(Custom Paragraph)":
    default_text = selected_sample.split(":", 1)[1].strip()

text_input = st.text_area(
    "Input Text:",
    value=default_text,
    height=120
)

if st.button("📊 Analyze", type="primary") or text_input:
    if not text_input.strip():
        st.warning("Please provide some text to analyze.")
    else:
        with st.spinner("Analyzing text..."):
            analysis = analyze_text(text_input)
            vocab_stats = extract_vocabulary_stats(text_input)

        st.markdown("---")
        st.markdown("### 📤 Output")

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Total Words", analysis["total_words"])
        m2.metric("Total Sentences", analysis["total_sentences"])
        m3.metric("Characters (with spaces)", analysis["total_characters"])
        m4.metric("Characters (no spaces)", analysis["total_characters_no_spaces"])

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Avg Sentence Length", f"{analysis['avg_sentence_length']} words")
        c2.metric("Avg Word Length", f"{analysis['avg_word_length']} chars")
        c3.metric("Lexical Diversity", f"{vocab_stats['lexical_diversity']}%")
        c4.metric("Stopwords Count", f"{vocab_stats['stopwords_count']}")

        # Readability metrics
        readability = analysis["readability"]
        r_col1, r_col2 = st.columns(2)

        with r_col1:
            fre = readability["flesch_reading_ease"]
            st.markdown(f"""
            <div style="background: #1E293B; border: 1px solid #334155; border-radius: 8px; padding: 16px;">
                <span style="color: #60A5FA; font-weight: 600;">Flesch Reading Ease:</span>
                <div style="font-size: 2rem; font-weight: 800; color: #F8FAFC;">{fre} / 100</div>
                <div style="font-size: 13.5px; color: #38BDF8; margin-top: 4px;">{readability['reading_ease_label']}</div>
            </div>
            """, unsafe_allow_html=True)

        with r_col2:
            fkgl = readability["flesch_kincaid_grade"]
            st.markdown(f"""
            <div style="background: #1E293B; border: 1px solid #334155; border-radius: 8px; padding: 16px;">
                <span style="color: #60A5FA; font-weight: 600;">Grade Level:</span>
                <div style="font-size: 2rem; font-weight: 800; color: #F8FAFC;">Grade {fkgl}</div>
                <div style="font-size: 13.5px; color: #38BDF8; margin-top: 4px;">{readability['grade_level_label']} Level</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # Charts Section
        chart_col1, chart_col2 = st.columns([1, 1])
        with chart_col1:
            st.markdown("#### POS Distribution")
            fig_pie = generate_pos_pie_chart(analysis["pos_distribution"])
            st.pyplot(fig_pie, use_container_width=True)

        with chart_col2:
            st.markdown("#### Grammatical Category Counts")
            fig_bar = generate_category_bar_chart(analysis)
            st.pyplot(fig_bar, use_container_width=True)

        st.markdown("---")
        st.markdown("#### Top Non-Stopword Vocabulary")
        top_words = vocab_stats["top_words"]
        if top_words:
            w_df = pd.DataFrame(top_words, columns=["Word", "Frequency"])
            st.dataframe(w_df, use_container_width=True, hide_index=True)
