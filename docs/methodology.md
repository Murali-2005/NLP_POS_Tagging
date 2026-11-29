# GrammAI: Detailed NLP Methodology & Algorithms

This document provides the formal mathematical formulations, algorithmic flows, and linguistic design choices utilized throughout the GrammAI application.

---

## 1. Text Preprocessing Methodology

### Normalization and Boundary Preservation
Unlike standard retrieval NLP pipelines where text is aggressively lowercased and stripped of punctuation, grammar error detection and POS tagging require strict case and boundary preservation:
- **Capitalization Preservation:** Initial capital letters serve as crucial orthographic features for distinguishing Proper Nouns (`PROPN`) from Common Nouns (`NOUN`), and detecting sentence-initial capitalization errors.
- **Whitespace Normalization:** Redundant horizontal whitespace (`\t`, multiple spaces) is collapsed into a single space, while preserving structural line breaks.

### Sentence Segmentation Heuristic
Sentence boundary detection handles punctuation ambiguities (e.g., distinguishing abbreviations from sentence terminals):
$$\text{Boundary} = (?<!\b(Mr|Mrs|Ms|Dr|Prof|Sr|Jr|vs|etc|e\.g|i\.e)\.)(?<=[.!?])\s+(?=[A-Z0-9"\'\(\[])]$$

---

## 2. Part-of-Speech Tagging Methodology

### Universal Dependencies Framework
GrammAI standardizes all syntactic annotations against the Universal Dependencies (UD) tagset, comprising 16 core tags:
1. `NOUN`: Noun (nominal core)
2. `PROPN`: Proper Noun (named entities)
3. `VERB`: Verb (main lexical predication)
4. `AUX`: Auxiliary Verb (tense/aspect/voice helper)
5. `ADJ`: Adjective (noun modifier)
6. `ADV`: Adverb (verb/adjective modifier)
7. `PRON`: Pronoun (nominal substitute)
8. `DET`: Determiner (specifier)
9. `ADP`: Adposition / Preposition
10. `CCONJ`: Coordinating Conjunction
11. `SCONJ`: Subordinating Conjunction
12. `NUM`: Numeral
13. `PART`: Particle
14. `PUNCT`: Punctuation
15. `INTJ`: Interjection
16. `SYM` / `X`: Symbol or unclassified

### Statistical Tagging with spaCy (`en_core_web_sm`)
spaCy utilizes a Transition-Based Named Entity and POS Parser driven by contextual Bloom embeddings and convolutional sub-token feature extractors:
$$P(t_i \mid w_i, \text{context}) = \text{softmax}(W \cdot \phi(w_{i-2 \dots i+2}, t_{i-1}))$$

---

## 3. Grammar Error Detection & Correction Pipeline

### Dual-Engine Hybrid Strategy
1. **LanguageTool Server / API Engine:** An open-source constraint-based grammar checker using XML-defined pattern rules, n-gram corpus statistics, and morphological dictionary lookups.
2. **Deterministic Linguistic Rule Fallback Engine:** Formulated to guarantee zero external downtime, 100% offline student privacy, and predictable handling of learner error patterns:
   - **Subject-Verb Agreement (SVA):**
     - Singular pronouns (*She*, *He*, *It*) co-occurring with bare present-tense verbs (*go*, *have*, *do*, *don't*) $\rightarrow$ inflected forms (*goes*, *has*, *does*, *doesn't*).
     - Plural pronouns (*They*, *We*, *You*) co-occurring with singular auxiliaries (*is*, *has*, *was*) $\rightarrow$ plural forms (*are*, *have*, *were*).
   - **Incorrect Verb Forms:**
     - Past participle mismatches (*has went* $\rightarrow$ *has gone*, *did wrote* $\rightarrow$ *did write*).
   - **Article Collocation:**
     - Indefinite article vowel phoneme alignment (*a apple* $\rightarrow$ *an apple*, *an book* $\rightarrow$ *a book*).
   - **Common Confusions & Homophones:**
     - Possessive vs. contraction confusion (*their* vs. *there*, *your* vs. *you're*, *its* vs. *it's*).

### Non-Destructive Character Offset Replacement
Corrections are applied in reverse offset order ($i_k > i_{k-1}$) to prevent character index misalignment during substitution.

---

## 4. Readability and Text Complexity Metrics

### Flesch Reading Ease (FRE)
Measures text readability on a 100-point scale:
$$FRE = 206.835 - 1.015 \left(\frac{\text{Total Words}}{\text{Total Sentences}}\right) - 84.6 \left(\frac{\text{Total Syllables}}{\text{Total Words}}\right)$$

### Flesch-Kincaid Grade Level (FKGL)
Maps textual complexity to United States school grade levels:
$$FKGL = 0.39 \left(\frac{\text{Total Words}}{\text{Total Sentences}}\right) + 11.8 \left(\frac{\text{Total Syllables}}{\text{Total Words}}\right) - 15.59$$
