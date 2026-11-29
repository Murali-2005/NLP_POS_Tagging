"""
GrammAI – Intelligent Grammar Checking and POS Tagging System
Main Application Entry Point (Direct Input & Output)
"""

import streamlit as st
import pandas as pd
from src.grammar_checker import check_grammar
from src.pos_tagger import tag_parts_of_speech, render_html_badges
from src.text_analyzer import analyze_text
from src.utils import get_side_by_side_diff, load_sample_sentences, check_system_diagnostics
from src.report_generator import export_corrected_txt, export_grammar_errors_csv, export_pdf_report

# Page Configuration
st.set_page_config(
    page_title="GrammAI - Grammar & POS System",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for clean dark dashboard
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 800;
        color: #F8FAFC;
        margin-bottom: 4px;
        letter-spacing: -0.5px;
    }
    .sub-header {
        font-size: 1.05rem;
        font-weight: 500;
        color: #94A3B8;
        margin-bottom: 20px;
    }
    .io-card {
        background: #1E293B;
        border: 1px solid #334155;
        border-radius: 8px;
        padding: 16px;
        margin-bottom: 16px;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/artificial-intelligence.png", width=60)
    st.markdown("### **GrammAI**")
    st.caption("Grammar Checker & POS Tagger")
    st.markdown("---")
    
    st.markdown("#### 🧭 **Pages**")
    st.markdown("""
    - [Home](#)
    - [1. Grammar Checker](1_Grammar_Checker)
    - [2. POS Tagging](2_POS_Tagging)
    - [3. Text Analysis](3_Text_Analysis)
    - [4. Evaluation](4_Evaluation)
    """)
    st.markdown("---")
    
    # Engine Status
    st.markdown("#### ⚙️ **Status**")
    diag = check_system_diagnostics()
    if diag.get("spacy_model_ready"):
        st.success("spaCy: en_core_web_sm Ready")
    else:
        st.info("spaCy: Active")
        
    if diag.get("languagetool_installed"):
        st.success("Grammar: LanguageTool Ready")
    else:
        st.info("Grammar: Rule Engine Ready")

# Main Header
st.markdown('<div class="main-header">🧠 GrammAI</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Intelligent Grammar Checking and Part-of-Speech Tagging</div>', unsafe_allow_html=True)

# INPUT SECTION
st.markdown("### 📥 Input Text")

samples = load_sample_sentences()
sample_options = ["(Custom Input)"] + [f"{s['category']}: {s['sentence']}" for s in samples]
selected_option = st.selectbox("Quick-load an example sentence:", sample_options, index=1)

default_text = "She go to college every day. They is playing cricket."
if selected_option != "(Custom Input)":
    default_text = selected_option.split(":", 1)[1].strip()

user_input = st.text_area(
    "Enter text to check:",
    value=default_text,
    height=120,
    help="Enter any sentence or paragraph."
)

c1, c2 = st.columns([1, 5])
with c1:
    analyze_btn = st.button("🚀 Analyze Text", type="primary", use_container_width=True)
with c2:
    if st.button("🧹 Clear Input", use_container_width=False):
        user_input = ""
        st.rerun()

# OUTPUT SECTION
if analyze_btn or user_input:
    if not user_input.strip():
        st.warning("Please enter some text to analyze.")
    else:
        with st.spinner("Analyzing text..."):
            g_res = check_grammar(user_input)
            tokens = tag_parts_of_speech(user_input)
            stats = analyze_text(user_input)

        orig = g_res["original_text"]
        corr = g_res["corrected_text"]
        errs = g_res["errors"]

        st.markdown("---")
        st.markdown("### 📤 Output Results")

        # Top Metric Counts
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Errors Detected", len(errs))
        m2.metric("Total Words", stats["total_words"])
        m3.metric("Total Sentences", stats["total_sentences"])
        m4.metric("Reading Ease", f"{stats['readability']['flesch_reading_ease']} / 100")

        # Output Tabs
        tab_grammar, tab_pos, tab_stats = st.tabs(["✍️ Grammar & Corrections", "🏷️ POS Tagging", "📊 Text Statistics"])

        # TAB 1: GRAMMAR & CORRECTIONS
        with tab_grammar:
            st.markdown("#### Side-by-Side Comparison")
            st.markdown(get_side_by_side_diff(orig, corr), unsafe_allow_html=True)

            col_o, col_c = st.columns(2)
            with col_o:
                st.markdown("**Original Text:**")
                st.text_area("orig", value=orig, height=100, disabled=True, label_visibility="collapsed")
            with col_c:
                st.markdown("**Corrected Text:**")
                st.text_area("corr", value=corr, height=100, disabled=True, label_visibility="collapsed")

            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown(f"#### Detected Errors ({len(errs)} found):")
            if not errs:
                st.success("✅ No grammatical or spelling errors detected! Text is correct.")
            else:
                for i, err in enumerate(errs, 1):
                    badge_color = "#EF4444" if err.get("category", "") == "Spelling" else "#3B82F6"
                    st.markdown(f"""
                    <div style="background: #1E293B; border: 1px solid #334155; border-left: 5px solid {badge_color}; border-radius: 6px; padding: 12px 16px; margin-bottom: 10px;">
                        <span style="font-weight: 700; font-size: 15px; color: #F8FAFC;">
                            {i}. <span style="color: #F87171; text-decoration: line-through;">"{err['original']}"</span> → <span style="color: #4ADE80; font-weight: 800;">"{err['suggestion']}"</span>
                        </span>
                        <span style="background: #334155; color: #CBD5E1; padding: 2px 8px; border-radius: 4px; font-size: 11px; margin-left: 8px;">{err.get('category', 'Grammar')}</span>
                        <div style="font-size: 13.5px; color: #CBD5E1; margin-top: 4px;">
                            {err['message']}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

        # TAB 2: POS TAGGING
        with tab_pos:
            st.markdown("#### Word-Level POS Tags")
            st.markdown(render_html_badges(tokens), unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown("#### Token Details Table")
            pos_df = pd.DataFrame([
                {
                    "Token": t["token"],
                    "POS Tag": t["pos"],
                    "Role": t["description"].split("–")[0].strip(),
                    "Lemma (Base Form)": t["lemma"],
                    "Dependency": t["dep"]
                }
                for t in tokens
            ])
            st.dataframe(pos_df, use_container_width=True, hide_index=True)

        # TAB 3: TEXT STATISTICS
        with tab_stats:
            s1, s2, s3, s4 = st.columns(4)
            s1.metric("Characters (with spaces)", stats["total_characters"])
            s2.metric("Characters (no spaces)", stats["total_characters_no_spaces"])
            s3.metric("Avg Sentence Length", f"{stats['avg_sentence_length']} words")
            s4.metric("Avg Word Length", f"{stats['avg_word_length']} chars")

            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown(f"**Educational Grade Level:** {stats['readability']['grade_level_label']} ({stats['readability']['reading_ease_label']})")

            # Category count breakdown
            st.markdown("#### Grammatical Category Breakdown")
            cat_df = pd.DataFrame([
                {"Category": "Nouns", "Count": stats["noun_count"]},
                {"Category": "Verbs", "Count": stats["verb_count"]},
                {"Category": "Adjectives", "Count": stats["adj_count"]},
                {"Category": "Adverbs", "Count": stats["adv_count"]},
                {"Category": "Pronouns", "Count": stats["pron_count"]},
            ])
            st.dataframe(cat_df, use_container_width=True, hide_index=True)

        # DOWNLOAD SECTION
        st.markdown("---")
        st.markdown("### 📥 Download Reports")
        d1, d2, d3 = st.columns(3)
        with d1:
            st.download_button(
                label="📄 Download Corrected Text (.txt)",
                data=export_corrected_txt(orig, corr, errs),
                file_name="GrammAI_Output.txt",
                mime="text/plain",
                use_container_width=True
            )
        with d2:
            st.download_button(
                label="📊 Download Errors Log (.csv)",
                data=export_grammar_errors_csv(errs),
                file_name="GrammAI_Errors.csv",
                mime="text/csv",
                use_container_width=True
            )
        with d3:
            st.download_button(
                label="📑 Download Full Report (.pdf)",
                data=export_pdf_report(orig, corr, errs, tokens, stats),
                file_name="GrammAI_Report.pdf",
                mime="application/pdf",
                use_container_width=True
            )
