# GrammAI: System Architecture & Visual Diagrams

This document contains visual diagrams illustrating the system architecture, component relationships, and user interaction flows within GrammAI.

---

## 1. System Architecture Diagram

```mermaid
flowchart TD
    User([Student / User]) -->|Input Text| StreamlitUI["Streamlit Presentation Tier (Pages 1-5)"]
    
    subgraph CoreNLP ["GrammAI Core NLP Engine (src/)"]
        direction TB
        Preproc["Preprocessing Module<br>(Normalizer & Segmenter)"]
        POSTagger["POS Tagger Module<br>(spaCy en_core_web_sm / NLTK)"]
        GrammarEngine["Grammar Checking Engine<br>(LanguageTool + Rule Graph)"]
        TextAnalyzer["Text & Readability Analyzer<br>(Flesch Indices & Syllables)"]
        DiffEngine["Diff Alignment Engine<br>(SequenceMatcher)"]
        ReportGen["Report Generator<br>(ReportLab PDF / CSV / TXT)"]
    end
    
    subgraph DataTier ["Datasets & Storage (data/)"]
        POSEval["pos_evaluation.csv<br>(Gold Annotated Tokens)"]
        GrammarEval["grammar_evaluation.csv<br>(Curated Sentences)"]
        Samples["sample_sentences.csv"]
    end
    
    StreamlitUI --> Preproc
    Preproc --> POSTagger
    Preproc --> GrammarEngine
    Preproc --> TextAnalyzer
    
    GrammarEngine --> DiffEngine
    DiffEngine --> StreamlitUI
    POSTagger --> StreamlitUI
    TextAnalyzer --> StreamlitUI
    
    CoreNLP --> ReportGen
    ReportGen -->|PDF, CSV, TXT Downloads| User
    
    DataTier -->|Evaluation Benchmarks| CoreNLP
```

---

## 2. End-to-End NLP Processing Workflow

```mermaid
sequenceDiagram
    autonumber
    actor User as Student / User
    participant UI as Streamlit UI
    participant Prep as Preprocessing (src/preprocessing.py)
    participant POS as POS Tagger (src/pos_tagger.py)
    participant GE as Grammar Checker (src/grammar_checker.py)
    participant TA as Text Analyzer (src/text_analyzer.py)
    participant Diff as Visual Diff (src/utils.py)
    
    User->>UI: Submits raw text
    UI->>Prep: normalize_whitespace(text) & segment_sentences(text)
    Prep-->>UI: Normalized sentences & tokens
    
    par Syntactic Parsing
        UI->>POS: tag_parts_of_speech(text)
        POS-->>UI: Tokens, Universal Tags, Lemmas, Morphologies
    and Grammar Inspection
        UI->>GE: check_grammar(text)
        GE-->>UI: Error Spans, Categories, Explanations, Corrected Text
    and Statistical Profiling
        UI->>TA: analyze_text(text)
        TA-->>UI: Word counts, Flesch scores, Matplotlib charts
    end
    
    UI->>Diff: get_side_by_side_diff(orig, corr)
    Diff-->>UI: HTML formatted diff badges
    UI-->>User: Renders interactive dashboard & download options
```

---

## 3. Use-Case Diagram

```mermaid
flowchart LR
    Student((Student / Learner))
    Teacher((Educator / Reviewer))
    
    UC1([Analyze Grammar & Spelling])
    UC2([Inspect Side-by-Side Correction])
    UC3([View Word-Level POS Tags])
    UC4([Assess Sentence Readability Level])
    UC5([Download PDF / CSV / TXT Reports])
    UC6([Run Empirical Benchmarks])
    
    Student --> UC1
    Student --> UC2
    Student --> UC3
    Student --> UC4
    Student --> UC5
    
    Teacher --> UC1
    Teacher --> UC4
    Teacher --> UC5
    Teacher --> UC6
```
