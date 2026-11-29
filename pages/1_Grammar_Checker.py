"""
GrammAI - Page 1: Grammar Checking and Correction
Clean Input and Output Interface
"""

import streamlit as st
import pandas as pd
from src.grammar_checker import check_grammar
from src.text_analyzer import analyze_text
from src.pos_tagger import tag_parts_of_speech
from src.utils import get_side_by_side_diff, load_sample_sentences
from src.report_generator import export_corrected_txt, export_grammar_errors_csv, export_pdf_report

st.set_page_config(page_title="Grammar Checker - GrammAI", page_icon="✍️", layout="wide")

st.markdown("# ✍️ Grammar Checker")
st.markdown("Enter any sentence or paragraph to detect errors and view corrected output.")

# Sample sentence loader
sample_data = load_sample_sentences()
sample_options = ["(Custom Input)"] + [f"{s['category']}: {s['sentence']}" for s in sample_data]
selected_sample = st.selectbox("Quick-load an example sentence:", sample_options, index=1)

default_text = "She go to college every day. They is playing cricket."
if selected_sample != "(Custom Input)":
    default_text = selected_sample.split(":", 1)[1].strip()

user_input = st.text_area(
    "Input Text:",
    value=default_text,
    height=140,
    help="Type or paste any English text."
)

col_btn1, col_btn2 = st.columns([1, 4])
with col_btn1:
    analyze_clicked = st.button("🔍 Check Grammar", type="primary", use_container_width=True)
with col_btn2:
    if st.button("🧹 Clear", use_container_width=False):
        user_input = ""
        st.rerun()

if analyze_clicked or user_input:
    if not user_input.strip():
        st.info("Please enter text above to begin analysis.")
    else:
        with st.spinner("Checking grammar..."):
            result = check_grammar(user_input)
            orig_text = result["original_text"]
            corr_text = result["corrected_text"]
            errors = result["errors"]

        grammar_errs = [e for e in errors if e.get("category", "") != "Spelling"]
        spelling_errs = [e for e in errors if e.get("category", "") == "Spelling"]

        st.markdown("---")
        st.markdown("### 📤 Output")

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Total Errors", len(errors))
        m2.metric("Grammar Errors", len(grammar_errs))
        m3.metric("Spelling Mistakes", len(spelling_errs))
        m4.metric("Status", "All Clean" if len(errors) == 0 else "Needs Correction")

        # Side by side visual diff
        st.markdown("#### Comparison")
        st.markdown(get_side_by_side_diff(orig_text, corr_text), unsafe_allow_html=True)

        col_orig, col_corr = st.columns(2)
        with col_orig:
            st.markdown("**Original Text:**")
            st.text_area("Original", value=orig_text, height=110, disabled=True, label_visibility="collapsed")
        with col_corr:
            st.markdown("**Corrected Text:**")
            st.text_area("Corrected", value=corr_text, height=110, disabled=True, label_visibility="collapsed")

        # Detailed error breakdown
        st.markdown(f"#### Detected Errors ({len(errors)} found):")
        if not errors:
            st.success("🎉 **No errors found!** Text is grammatically correct.")
        else:
            for idx, err in enumerate(errors, 1):
                cat = err.get("category", "Grammar")
                badge_color = "#EF4444" if cat == "Spelling" else "#3B82F6"
                st.markdown(f"""
                <div style="background: #1E293B; border: 1px solid #334155; border-left: 5px solid {badge_color}; border-radius: 6px; padding: 12px 16px; margin-bottom: 10px;">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px;">
                        <span style="font-weight: 700; font-size: 15px; color: #F8FAFC;">
                            {idx}. <span style="color: #F87171; text-decoration: line-through;">"{err['original']}"</span> → <span style="color: #4ADE80; font-weight: 800;">"{err['suggestion']}"</span>
                        </span>
                        <span style="background: #334155; color: #CBD5E1; padding: 2px 8px; border-radius: 4px; font-size: 11px; font-weight: 600;">{cat}</span>
                    </div>
                    <div style="font-size: 13.5px; color: #CBD5E1;">
                        {err['message']}
                    </div>
                </div>
                """, unsafe_allow_html=True)

        # Download section
        st.markdown("---")
        st.markdown("#### Download Output")
        d_col1, d_col2, d_col3 = st.columns(3)

        with d_col1:
            st.download_button(
                label="📄 Download Corrected Text (.txt)",
                data=export_corrected_txt(orig_text, corr_text, errors),
                file_name="GrammAI_Corrected.txt",
                mime="text/plain",
                use_container_width=True
            )

        with d_col2:
            st.download_button(
                label="📊 Download Error Log (.csv)",
                data=export_grammar_errors_csv(errors),
                file_name="GrammAI_Errors.csv",
                mime="text/csv",
                use_container_width=True
            )

        with d_col3:
            analysis = analyze_text(orig_text)
            tokens = tag_parts_of_speech(orig_text)
            st.download_button(
                label="📑 Download Report (.pdf)",
                data=export_pdf_report(orig_text, corr_text, errors, tokens, analysis),
                file_name="GrammAI_Report.pdf",
                mime="application/pdf",
                use_container_width=True
            )
