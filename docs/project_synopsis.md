# GrammAI: Intelligent Grammar Checking and POS Tagging System
## Complete Academic Project Synopsis for B.Tech / B.E. Computer Science & Engineering

---

### 1. Project Title
**GrammAI – Intelligent Grammar Checking and Part-of-Speech (POS) Tagging System**

### 2. Abstract
Natural Language Processing (NLP) plays a transformative role in digital educational technology and intelligent tutoring systems. However, existing writing assistants frequently rely on opaque cloud services that expose sensitive student writing, lack syntactic explainability, and fail to provide pedagogical transparency regarding underlying grammatical mechanics. **GrammAI** is a locally executable, privacy-preserving, and explainable NLP educational assistant designed to analyze user text, identify and categorize grammatical errors, provide pedagogical justifications, perform Part-of-Speech (POS) tagging using the Universal Dependencies framework, and extract structural text metrics. The system features a dual-engine grammar architecture integrating LanguageTool with a deterministic linguistic fallback rule graph, coupled with spaCy and NLTK for morphological analysis. Empirical evaluation demonstrates high precision in error detection and robust syntactic tagging across gold-standard datasets.

### 3. Introduction
Writing proficiency is essential for academic and professional success. Non-native English speakers and engineering students regularly make predictable grammatical errors involving subject-verb agreement, irregular verb inflections, indefinite article selection, and prepositional collocations. GrammAI bridges the gap between commercial spell-checkers and formal linguistic education by combining automated error correction with comprehensive syntactic token breakdown and readability analysis.

### 4. Problem Statement
Commercial writing tools (e.g., Grammarly) operate as closed proprietary cloud platforms requiring paid subscriptions or constant remote internet access. They present three major drawbacks for academic institutions:
1. **Privacy Concerns:** Private student writing is transmitted to third-party commercial servers.
2. **Absence of Pedagogical Explanations:** Corrections are often presented as prescriptive replacements without linguistic rationales.
3. **Lack of Syntactic Transparency:** Students do not learn the grammatical components (parts of speech, base lemmas, dependencies) constituting their sentences.

### 5. Objectives
1. Develop an offline-capable, locally runnable NLP web application in Python using Streamlit.
2. Implement automated grammar error detection covering subject-verb agreement, verb forms, tenses, articles, and spelling.
3. Provide human-readable, educational explanations for every detected error.
4. Implement a robust POS tagging module using spaCy's English statistical model and NLTK, mapping tokens to the Universal POS tagset.
5. Compute comprehensive text statistics, lexical diversity, and standard readability scores (Flesch Reading Ease and Flesch-Kincaid Grade Level).
6. Enable multi-format report exports (TXT, CSV, and ReportLab PDF).
7. Benchmark the system against human-annotated gold-standard evaluation datasets without fabricated metrics.

### 6. Existing System vs. Proposed System
| Feature | Existing Commercial Tools | Traditional Rule Checkers | Proposed GrammAI System |
|---|---|---|---|
| **Execution Environment** | Remote Cloud Only | Local | Local, Offline & Transparent |
| **Privacy Guarantee** | Data stored on 3rd-party servers | Private | 100% Student Privacy (Local First) |
| **Linguistic Explanations** | Minimal / Generic | Rigid regex alerts | Comprehensive Linguistic Rules + Reasons |
| **POS Tagging Integration** | None (Hidden) | None | Full Universal POS Tagging + Visual Badges |
| **Readability Metrics** | Gated / Premium | Not included | Included (Flesch Ease & Grade Level) |
| **Empirical Evaluation** | Undisclosed proprietary metrics | None | Reproducible Gold-Standard Benchmark Suite |
| **Cost & Dependencies** | Paid subscription / API keys | Open source | 100% Free, Open-Source Python Stack |

### 7. Technologies Used
- **Programming Language:** Python 3.10 – 3.12
- **Web Dashboard Framework:** Streamlit
- **NLP & Morphological Modeling:** spaCy (`en_core_web_sm`), NLTK
- **Grammar Engine:** LanguageTool (`language_tool_python`) + Rule-Based Linguistic Engine
- **Data Analysis & Metrics:** Pandas, Scikit-learn, NumPy
- **Visualizations:** Matplotlib, Seaborn
- **Automated Reporting:** ReportLab (PDF), CSV, TXT
- **Testing Framework:** Pytest

### 8. System Architecture & Workflow
The NLP pipeline follows a linear, decoupled flow:
`Text Input` → `Whitespace Normalization` → `Sentence Segmentation` → `Tokenization` → `POS Tagging & Lemmatization` → `Grammar Error Detection` → `Error Correction & Visual Diff` → `Linguistic Analytics` → `Empirical Evaluation` → `Export Multi-Format Reports`.

### 9. Hardware & Software Requirements
- **Operating System:** Windows 10/11, macOS, or Linux.
- **Hardware:** Any modern multi-core x86_64 / ARM processor (Core i3/Ryzen 3 or better), 4 GB RAM, 2 GB free disk storage. No GPU required.
- **Software:** Python 3.10+, pip, modern web browser (Edge, Chrome, Firefox). Optional: Java 8+ for local LanguageTool standalone server.

### 10. Educational Applications
- **Engineering Writing Centers:** Assisting technical students in drafting lab reports, research papers, and theses.
- **ESL / EFL Classrooms:** Aiding non-native English learners in mastering subject-verb agreement and article distinctions.
- **CogniLearn Educational Integration:** GrammAI's decoupled Python modules can be integrated directly into learning platforms.

### 11. Limitations & Future Scope
- **Limitations:** Multi-sentence rhetorical coherence and subtle academic stylistic nuances are beyond the scope of token-level grammar rules.
- **Future Scope:** Transformer-based neural grammar error correction (GEC) fine-tuning (e.g., T5-base), REST API microservice containerization, and multilingual cross-lingual POS tagging.
