"""
GrammAI - Page 2: Part-of-Speech Tagging
Clean Input and Output Interface
"""

import streamlit as st
import pandas as pd
from src.pos_tagger import tag_parts_of_speech, render_html_badges
from src.report_generator import export_pos_csv
from src.utils import load_sample_sentences

st.set_page_config(page_title="POS Tagging - GrammAI", page_icon="🏷️", layout="wide")

st.markdown("# 🏷️ Part-of-Speech Tagging")
st.markdown("Enter a sentence to identify the grammatical role of every word.")

# Sample sentence loader
samples = load_sample_sentences()
sample_options = ["(Custom Input)"] + [f"{s['category']}: {s['sentence']}" for s in samples]
selected_sample = st.selectbox("Quick-load an example sentence:", sample_options, index=2)

default_text = "The intelligent student completed the assignment quickly."
if selected_sample != "(Custom Input)":
    default_text = selected_sample.split(":", 1)[1].strip()

sentence_input = st.text_input(
    "Input Sentence:",
    value=default_text,
    help="Enter an English sentence."
)

if st.button("🏷️ Tag Parts of Speech", type="primary") or sentence_input:
    if not sentence_input.strip():
        st.info("Please enter a sentence above.")
    else:
        with st.spinner("Tagging tokens..."):
            tokens = tag_parts_of_speech(sentence_input)

        st.markdown("---")
        st.markdown("### 📤 Output")

        st.markdown("#### Visual Tokens")
        st.markdown(render_html_badges(tokens), unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("#### Token Details")

        table_rows = []
        for t in tokens:
            table_rows.append({
                "Word": t["token"],
                "POS Tag": t["pos"],
                "Role": t["description"].split("–")[0].strip(),
                "Base Lemma": t["lemma"],
                "Syntactic Dependency": t.get("dep", "N/A"),
                "Morphology": t.get("morphology", "None")
            })

        pos_df = pd.DataFrame(table_rows)
        st.dataframe(pos_df, use_container_width=True, hide_index=True)

        # Download POS CSV
        csv_data = export_pos_csv(tokens)
        st.download_button(
            label="📥 Download POS Table (.csv)",
            data=csv_data,
            file_name="GrammAI_POS_Output.csv",
            mime="text/csv"
        )
