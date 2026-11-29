# GrammAI – Intelligent Grammar Checking and POS Tagging System

> **"Write Better. Understand Language. Improve Every Sentence."**
> 
> Academic Natural Language Processing (NLP) Project for Computer Science & Engineering.

---

## 📌 Project Overview

**GrammAI** is an NLP-powered educational writing assistant designed to analyze user text, identify grammatical and spelling errors, provide clear linguistic explanations, and perform Part-of-Speech (POS) tagging using the Universal Dependencies framework.

The system is developed locally in Python using Streamlit, spaCy, NLTK, and LanguageTool, with a dedicated deterministic linguistic fallback engine for complete offline execution and privacy preservation.

---

## 🚀 Key Features

1. **Intelligent Grammar & Spelling Checker (Module 1):**
   - Detects Subject-Verb Agreement mismatches (*She go* → *She goes*, *They is* → *They are*).
   - Detects incorrect verb forms and tenses (*has went* → *has gone*, *did wrote* → *did write*).
   - Validates indefinite article usage (*a apple* → *an apple*).
   - Fixes homophone confusions (*their/there*, *your/you're*, *its/it's*).
   - Identifies spelling mistakes and duplicate words.
   - Provides transparent pedagogical explanations for every error.

2. **Universal Part-of-Speech Tagging (Module 2):**
   - Tokenizes text and tags words according to the 16 Universal POS categories (`NOUN`, `VERB`, `ADJ`, `ADV`, `PRON`, etc.).
   - Extracts base dictionary lemmas and syntactic dependencies.
   - Renders interactive color-coded visual token badges.

3. **Sentence & Linguistic Text Analysis (Module 3):**
   - Word count, sentence count, character counts, average sentence length.
   - Readability indices: **Flesch Reading Ease** and **Flesch-Kincaid Grade Level**.
   - Matplotlib graphical visualizations: POS distribution pie chart and category frequency bar chart.

4. **Side-by-Side Text Comparison (Module 4):**
   - Word-level HTML diff highlighting deleted errors (red strikethrough) and inserted corrections (green bold).

5. **Multi-Format Report Generation (Module 5):**
   - Download corrected text as **TXT**.
   - Download POS tagging table as **CSV**.
   - Download detected error report as **CSV**.
   - Download complete academic summary report as a formatted **PDF** (via ReportLab).

6. **Empirical Evaluation & Benchmarks:**
   - Benchmarked on curated datasets: `data/pos_evaluation.csv` and `data/grammar_evaluation.csv`.
   - Computes Precision, Recall, F1-score, Latency, and Confusion Matrices.

---

## 💻 Windows Installation and Execution Guide

Follow these exact steps to run GrammAI on Windows 10/11 using PowerShell or VS Code terminal:

### Step 1: Extract the Project ZIP
Extract `GrammAI_NLP_Project.zip` to your desired directory (e.g., `C:\Projects\GrammAI`).

### Step 2: Open in VS Code
Open VS Code, click **File > Open Folder...**, and select the folder containing `app.py`.

### Step 3: Create a Virtual Environment
Open a PowerShell terminal (`Ctrl + ~`) in VS Code:
```powershell
python -m venv .venv
```

### Step 4: Activate the Virtual Environment
```powershell
.venv\Scripts\Activate.ps1
```
*(Note: If you receive an `Execution_Policies` restriction in PowerShell, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` and rerun the activate command).*

### Step 5: Install Project Dependencies
```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Step 6: Install the spaCy English Language Model
```powershell
python -m spacy download en_core_web_sm
```

### Step 7: LanguageTool Configuration
GrammAI supports three execution modes:
- **Built-in Offline Rule Engine (Default Fallback):** Requires **zero setup** and works completely offline without Java or internet access.
- **Local LanguageTool Server:** If Java (JRE 8+) is installed on your machine, `language_tool_python` will automatically run a local LanguageTool background server.
- **Public LanguageTool API:** GrammAI includes a manual toggle under *Engine Configuration* to use the public API if desired. A privacy warning is explicitly shown.

### Step 8: Run the Streamlit Application
```powershell
streamlit run app.py
```

### Step 9: Open in Browser
Streamlit will automatically open your default browser. If not, navigate to:
```
http://localhost:8501
```

---

## 🧪 Running Automated Tests

To run the complete pytest test suite covering preprocessing, POS tagging, grammar correction, and text analysis:
```powershell
pytest -v
```

All test cases—including `She go to school`, `They is playing football`, and `The intelligent student completed the assignment quickly`—are validated.

---

## 📂 Project Architecture

```
GrammAI/
│
├── app.py                          # Streamlit Main Dashboard
├── requirements.txt                # Required Python packages
├── README.md                       # Documentation & Setup guide
├── run_app.bat                     # Windows one-click launcher
├── .gitignore
│
├── data/                           # Evaluation & Sample Datasets
│   ├── pos_evaluation.csv          # Gold-standard POS tokens
│   ├── grammar_evaluation.csv      # 102 curated error & control sentences
│   └── sample_sentences.csv        # Interactive demo sentences
│
├── src/                            # Reusable Core NLP Modules (CogniLearn Ready)
│   ├── __init__.py
│   ├── preprocessing.py            # Normalization, tokenization, segmentation
│   ├── pos_tagger.py               # spaCy & NLTK POS taggers
│   ├── grammar_checker.py          # LanguageTool & explainable rule engine
│   ├── text_analyzer.py            # Statistics, readability & charts
│   ├── evaluation.py               # Empirical benchmarking & metrics
│   ├── report_generator.py         # TXT, CSV, and ReportLab PDF exporters
│   └── utils.py                    # Diff visualizer & diagnostics
│
├── pages/                          # Multi-Page Streamlit Navigation
│   ├── 1_Grammar_Checker.py
│   ├── 2_POS_Tagging.py
│   ├── 3_Text_Analysis.py
│   ├── 4_Evaluation.py
│   └── 5_About_Project.py
│
├── docs/                           # Academic Project Documentation
│   ├── project_synopsis.md         # Complete academic synopsis
│   ├── methodology.md              # Mathematical formulations & algorithms
│   ├── system_architecture.md      # Mermaid architectural diagrams
│   └── results.md                  # Empirical evaluation discussion
│
└── tests/                          # Automated Pytest Suite
    ├── test_preprocessing.py
    ├── test_pos_tagger.py
    ├── test_grammar_checker.py
    ├── test_text_analyzer.py
    └── test_evaluation.py
```

---

## 🔌 CogniLearn Educational Integration

GrammAI is designed with a decoupled architecture. All core NLP logic resides in `src/` and returns standard Python dictionaries:

```python
from src.grammar_checker import check_grammar
from src.pos_tagger import tag_parts_of_speech
from src.text_analyzer import analyze_text

# 1. Grammar Checking
result = check_grammar("She go to college.")
print(result["corrected_text"])  # "She goes to college."
print(result["errors"])          # List of error dicts with categories and explanations

# 2. Part-of-Speech Tagging
tokens = tag_parts_of_speech("The intelligent student completed the assignment.")
print(tokens[0])  # {'token': 'The', 'pos': 'DET', 'lemma': 'the', ...}

# 3. Linguistic Analytics
analysis = analyze_text("GrammAI simplifies language learning.")
print(analysis["readability"])   # Flesch Reading Ease & Grade Level
```

---

## 🛠️ Troubleshooting & FAQs

- **Q: `python` is not recognized as an internal or external command.**
  - *Fix:* Ensure Python 3.10+ is installed and check "Add Python to PATH" during installation.
- **Q: spaCy raises `Can't find model 'en_core_web_sm'`.**
  - *Fix:* Run `python -m spacy download en_core_web_sm` inside your activated `.venv`. GrammAI will also fallback gracefully to deterministic tagging if the model is not found.
- **Q: LanguageTool fails to initialize.**
  - *Fix:* LanguageTool requires Java on your system. If Java is not present, GrammAI will automatically activate its built-in rule engine so the application continues running seamlessly.
- **Q: How do I export reports?**
  - *Fix:* On the **Grammar Checker** page, scroll down to *Download Analysis Reports* to export `.txt`, `.csv`, or `.pdf`.

---

## 📜 Academic Attribution

Developed as an academic Natural Language Processing capstone project for Computer Science Engineering.
Licensed under the MIT License.
