"""
GrammAI - Intelligent Grammar Checking and Correction Module
Integrates LanguageTool (Local and Public API) with a comprehensive,
explainable Rule-Based Linguistic Fallback Engine.
"""

import re
import logging
from typing import List, Dict, Any, Optional, Tuple

logger = logging.getLogger(__name__)

# Global LanguageTool instance cache
_LT_INSTANCE = None
_LT_INIT_ATTEMPTED = False
_LT_MODE_USED = "offline_rules"


# Comprehensive Linguistic Fallback Rules
# Each rule contains: (regex_pattern, replacement, category, explanation_template, rule_id)
FALLBACK_RULES = [
    # 1. Subject-Verb Agreement: Pronouns + Verbs
    (
        r"\b([Ss]he|[Hh]e|[Ii]t)\s+go\b",
        r"\1 goes",
        "Subject-Verb Agreement",
        "The third-person singular subject '{match_word_0}' requires the singular verb 'goes' in simple present tense.",
        "SVA_3RD_SING_GO"
    ),
    (
        r"\b([Tt]hey|[Ww]e|[Yy]ou)\s+is\b",
        r"\1 are",
        "Subject-Verb Agreement",
        "The plural/second-person subject '{match_word_0}' requires the plural auxiliary verb 'are'.",
        "SVA_PLURAL_IS"
    ),
    (
        r"\b([Ss]he|[Hh]e|[Ii]t)\s+have\b",
        r"\1 has",
        "Subject-Verb Agreement",
        "The singular subject '{match_word_0}' requires the singular auxiliary verb 'has'.",
        "SVA_SINGULAR_HAVE"
    ),
    (
        r"\b([Ii])\s+has\b",
        r"\1 have",
        "Subject-Verb Agreement",
        "The first-person singular pronoun 'I' requires the verb 'have'.",
        "SVA_I_HAS"
    ),
    (
        r"\b([Ss]he|[Hh]e|[Ii]t)\s+don't\b",
        r"\1 doesn't",
        "Subject-Verb Agreement",
        "The third-person singular subject '{match_word_0}' requires 'doesn't' instead of 'don't'.",
        "SVA_DONT_DOESNT"
    ),
    (
        r"\b([Tt]hey|[Ww]e)\s+has\b",
        r"\1 have",
        "Subject-Verb Agreement",
        "The plural subject '{match_word_0}' requires the plural verb 'have'.",
        "SVA_THEY_HAS"
    ),
    (
        r"\b([Tt]hey|[Ww]e)\s+was\b",
        r"\1 were",
        "Subject-Verb Agreement",
        "The plural subject '{match_word_0}' requires the plural past-tense verb 'were'.",
        "SVA_THEY_WAS"
    ),
    (
        r"\b([Ss]he|[Hh]e|[Ii]t)\s+were\b",
        r"\1 was",
        "Subject-Verb Agreement",
        "The singular subject '{match_word_0}' requires the singular past-tense verb 'was'.",
        "SVA_HE_WERE"
    ),
    (
        r"\b([Ss]he|[Hh]e)\s+do\b",
        r"\1 does",
        "Subject-Verb Agreement",
        "The singular subject '{match_word_0}' requires 'does' in the simple present tense.",
        "SVA_HE_DO"
    ),

    # 2. Auxiliary Verb Combinations & Non-standard Past Participles
    (
        r"\b([Hh]as|[Hh]ave|[Hh]ad)\s+went\b",
        r"\1 gone",
        "Incorrect Verb Form",
        "The auxiliary '{match_word_0}' must be followed by the past participle 'gone', not the simple past 'went'.",
        "VERB_FORM_PERFECT_GO"
    ),
    (
        r"\b([Dd]id|[Dd]idn't)\s+went\b",
        r"\1 go",
        "Incorrect Verb Form",
        "The auxiliary '{match_word_0}' must be followed by the base form 'go', not the past form 'went'.",
        "VERB_FORM_DID_BASE"
    ),
    (
        r"\b([Dd]id|[Dd]idn't)\s+played\b",
        r"\1 play",
        "Incorrect Verb Form",
        "The auxiliary '{match_word_0}' must be followed by the base form 'play'.",
        "VERB_FORM_DID_PLAY"
    ),
    (
        r"\b([Dd]id|[Dd]idn't)\s+wrote\b",
        r"\1 write",
        "Incorrect Verb Form",
        "The auxiliary '{match_word_0}' must be followed by the base form 'write'.",
        "VERB_FORM_DID_WRITE"
    ),
    (
        r"\b([Hh]as|[Hh]ave|[Hh]ad)\s+saw\b",
        r"\1 seen",
        "Incorrect Verb Form",
        "The auxiliary '{match_word_0}' requires the past participle 'seen', not the past tense 'saw'.",
        "VERB_FORM_PERFECT_SEE"
    ),
    (
        r"\b([Hh]as|[Hh]ave|[Hh]ad)\s+wrote\b",
        r"\1 written",
        "Incorrect Verb Form",
        "The auxiliary '{match_word_0}' requires the past participle 'written'.",
        "VERB_FORM_PERFECT_WRITE"
    ),

    # 3. Indefinite Article Usage (A vs. An & Uncountable Nouns)
    (
        r"\b[Aa]n?\s+(?:very\s+)?useful\s+(advice|information)\b",
        r"useful \1",
        "Article Usage",
        "Uncountable nouns (such as 'advice' or 'information') do not take 'a/an'; also 'useful' begins with a consonant 'y' sound.",
        "ARTICLE_USEFUL_UNCOUNTABLE"
    ),
    (
        r"\b[Aa]n?\s+(advice|information|furniture|luggage|baggage|equipment|homework)\b",
        r"\1",
        "Article Usage",
        "The noun '{match_word_1}' is uncountable and cannot be preceded by the indefinite article 'a/an'.",
        "ARTICLE_UNCOUNTABLE"
    ),
    (
        r"\b([Aa])\s+(?!(?:useful|university|unique|uniform|universal|user|usage|european|one)\b)([aeiouAEIOU][a-z]+)\b",
        r"an \2",
        "Article Usage",
        "Use the indefinite article 'an' before words beginning with a vowel sound.",
        "ARTICLE_A_AN"
    ),
    (
        r"\b([Aa]n)\s+(useful|university|unique|uniform|universal|user|usage|european)\b",
        r"a \2",
        "Article Usage",
        "Use 'a' instead of 'an' before '{match_word_1}', which begins with a consonant 'y' sound.",
        "ARTICLE_AN_CONSONANT_Y"
    ),
    (
        r"\b([Aa]n)\s+([bcdfghjklmnpqrstvwxyzBCDFGHJKLMNPQRSTVWXYZ][a-z]+)\b",
        r"a \2",
        "Article Usage",
        "Use the indefinite article 'a' before words beginning with a consonant sound.",
        "ARTICLE_AN_A"
    ),

    # 4. Common Confused Words & Prepositions
    (
        r"\b([Tt]heir)\s+(is|are|was|were)\b",
        r"There \2",
        "Confused Word",
        "Did you mean the existential adverb 'There' instead of the possessive pronoun 'Their'?",
        "CONFUSED_THEIR_THERE"
    ),
    (
        r"\b([Yy]our)\s+(welcome|right|wrong)\b",
        r"You're \2",
        "Confused Word",
        "Use the contraction 'You're' (you are) instead of the possessive pronoun 'Your'.",
        "CONFUSED_YOUR_YOURE"
    ),
    (
        r"\b([Ii]ts)\s+(a|an|the|very|not|going)\b",
        r"It's \2",
        "Confused Word",
        "Use the contraction 'It's' (it is / it has) instead of the possessive pronoun 'Its'.",
        "CONFUSED_ITS_IT_IS"
    ),
    (
        r"\bdepend\s+of\b",
        r"depend on",
        "Preposition Usage",
        "The verb 'depend' typically collocates with the preposition 'on', not 'of'.",
        "PREP_DEPEND_ON"
    ),
    (
        r"\binterested\s+for\b",
        r"interested in",
        "Preposition Usage",
        "The adjective 'interested' collocates with 'in', not 'for'.",
        "PREP_INTERESTED_IN"
    ),
    (
        r"\bcongratulate\s+for\b",
        r"congratulate on",
        "Preposition Usage",
        "We usually congratulate someone 'on' an achievement, not 'for'.",
        "PREP_CONGRATULATE_ON"
    ),

    # 5. Common Spelling Errors
    (
        r"\b([Rr])ecieve\b",
        r"\1eceive",
        "Spelling",
        "Spelling mistake: 'receive' follows the 'i before e except after c' rule.",
        "SPELL_RECEIVE"
    ),
    (
        r"\b([Tt])ommorow\b",
        r"\1omorrow",
        "Spelling",
        "Spelling mistake: 'tomorrow' has one 'm' and two 'r's.",
        "SPELL_TOMORROW"
    ),
    (
        r"\b([Ss])eparate\b",
        r"\1eparate",
        "Spelling",
        "Spelling check: note 'separate' has an 'a' after 'p'.",
        "SPELL_SEPARATE"
    ),
    (
        r"\b([Uu])ntill\b",
        r"\1ntil",
        "Spelling",
        "Spelling mistake: 'until' is spelled with a single 'l'.",
        "SPELL_UNTIL"
    ),
    (
        r"\b([Gg])rammer\b",
        r"\1rammar",
        "Spelling",
        "Spelling mistake: 'grammar' ends in '-ar', not '-er'.",
        "SPELL_GRAMMAR"
    ),
    (
        r"\b([Dd])efinately\b",
        r"\1efinitely",
        "Spelling",
        "Spelling mistake: 'definitely' is derived from 'definite'.",
        "SPELL_DEFINITELY"
    ),

    # 6. Duplicated Words
    (
        r"\b([A-Za-z]+)\s+\1\b",
        r"\1",
        "Punctuation & Syntax",
        "Repeated word: the word '{match_word_0}' appears twice consecutively.",
        "SYNTAX_DUPLICATE_WORD"
    ),

    # 7. Pronoun Case in Compound Subjects
    (
        r"\b([Mm]e)\s+and\s+my\s+([a-zA-Z]+)\b",
        r"my \2 and I",
        "Pronoun Case",
        "Use the nominative pronoun 'I' instead of the objective pronoun 'me' in a compound subject (e.g., '{suggestion}').",
        "PRONOUN_CASE_ME_MY"
    ),
    (
        r"\b([Mm]e)\s+and\s+([a-zA-Z]+)\b",
        r"\2 and I",
        "Pronoun Case",
        "Use the nominative pronoun 'I' instead of the objective pronoun 'me' in a compound subject (e.g., '{suggestion}').",
        "PRONOUN_CASE_ME_AND"
    ),

    # 8. Preposition 'for' + Base Verb
    (
        r"\bfor\s+(attend|visit|meet|watch|see|buy|learn|study|discuss|participate|help|collect|submit|make|take|do|play|write)\b",
        r"to \1",
        "Preposition & Verb Form",
        "The preposition 'for' cannot take the bare base verb '{match_word_1}'. Use the infinitive 'to {match_word_1}' to express purpose, or the gerund.",
        "PREP_FOR_BASE_VERB"
    ),

    # 9. Redundant Prepositions: discussed about -> discussed
    (
        r"\b(discuss|discusses|discussed|discussing)\s+about\b",
        r"\1",
        "Redundant Preposition",
        "The verb 'discuss' is transitive and directly takes an object without the preposition 'about'.",
        "PREP_DISCUSS_ABOUT"
    ),

    # 10. Stative Verb / Redundant Auxiliary: I am agree -> I agree
    (
        r"\b([Ii])\s+am\s+agree\b",
        r"\1 agree",
        "Incorrect Verb Form",
        "'Agree' is a verb and does not take the auxiliary 'am' before it. Use 'I agree'.",
        "VERB_AM_AGREE"
    ),
    (
        r"\b([Ww]e|[Yy]ou|[Tt]hey)\s+are\s+agree\b",
        r"\1 agree",
        "Incorrect Verb Form",
        "'Agree' is a verb; do not use the auxiliary 'are' before it.",
        "VERB_ARE_AGREE"
    ),
    (
        r"\b([Hh]e|[Ss]he)\s+is\s+agree\b",
        r"\1 agrees",
        "Incorrect Verb Form",
        "'Agree' is a verb; use 'agrees' without the auxiliary 'is'.",
        "VERB_IS_AGREE"
    ),

    # 11. Reporting Verb: told that -> said that
    (
        r"\b([Tt]old)\s+that\b",
        r"said that",
        "Verb Usage",
        "The verb 'told' requires an indirect object (e.g., 'told us that'). Use 'said that' when no listener is specified.",
        "VERB_TOLD_THAT"
    ),

    # 12. Infinitive Form: to success -> to succeed
    (
        r"\bto\s+success\b",
        r"to succeed",
        "Word Form",
        "Use the verb form 'succeed' after the infinitive marker 'to', not the noun 'success'.",
        "INFINITIVE_TO_SUCCEED"
    ),
    (
        r"\bto\s+failure\b",
        r"to fail",
        "Word Form",
        "Use the verb form 'fail' after the infinitive marker 'to', not the noun 'failure'.",
        "INFINITIVE_TO_FAIL"
    ),

    # 13. Auxiliary Did/Didn't + Past Tense -> Base Form
    (
        r"\b([Dd]id|[Dd]idn't)\s+understood\b",
        r"\1 understand",
        "Incorrect Verb Form",
        "The auxiliary '{match_word_0}' must be followed by the base verb form 'understand', not the past tense.",
        "VERB_FORM_DID_UNDERSTAND"
    ),
    (
        r"\b([Dd]id|[Dd]idn't)\s+knew\b",
        r"\1 know",
        "Incorrect Verb Form",
        "The auxiliary '{match_word_0}' must be followed by the base verb form 'know'.",
        "VERB_FORM_DID_KNOW"
    ),
    (
        r"\b([Dd]id|[Dd]idn't)\s+thought\b",
        r"\1 think",
        "Incorrect Verb Form",
        "The auxiliary '{match_word_0}' must be followed by the base verb form 'think'.",
        "VERB_FORM_DID_THINK"
    ),
    (
        r"\b([Dd]id|[Dd]idn't)\s+heard\b",
        r"\1 hear",
        "Incorrect Verb Form",
        "The auxiliary '{match_word_0}' must be followed by the base verb form 'hear'.",
        "VERB_FORM_DID_HEAR"
    ),
    (
        r"\b([Dd]id|[Dd]idn't)\s+felt\b",
        r"\1 feel",
        "Incorrect Verb Form",
        "The auxiliary '{match_word_0}' must be followed by the base verb form 'feel'.",
        "VERB_FORM_DID_FEEL"
    ),
    (
        r"\b([Dd]id|[Dd]idn't)\s+found\b",
        r"\1 find",
        "Incorrect Verb Form",
        "The auxiliary '{match_word_0}' must be followed by the base verb form 'find'.",
        "VERB_FORM_DID_FIND"
    ),
    (
        r"\b([Dd]id|[Dd]idn't)\s+gave\b",
        r"\1 give",
        "Incorrect Verb Form",
        "The auxiliary '{match_word_0}' must be followed by the base verb form 'give'.",
        "VERB_FORM_DID_GIVE"
    ),
    (
        r"\b([Dd]id|[Dd]idn't)\s+told\b",
        r"\1 tell",
        "Incorrect Verb Form",
        "The auxiliary '{match_word_0}' must be followed by the base verb form 'tell'.",
        "VERB_FORM_DID_TELL"
    ),
    (
        r"\b([Dd]id|[Dd]idn't)\s+spoke\b",
        r"\1 speak",
        "Incorrect Verb Form",
        "The auxiliary '{match_word_0}' must be followed by the base verb form 'speak'.",
        "VERB_FORM_DID_SPEAK"
    ),
    (
        r"\b([Dd]id|[Dd]idn't)\s+worked\b",
        r"\1 work",
        "Incorrect Verb Form",
        "The auxiliary '{match_word_0}' must be followed by the base verb form 'work'.",
        "VERB_FORM_DID_WORK"
    ),

    # 14. Uncountable Nouns with Plural Verbs: information were -> information was
    (
        r"\b(information|furniture|luggage|baggage|equipment|advice|news|knowledge|traffic|homework|research|evidence)\s+were\b",
        r"\1 was",
        "Subject-Verb Agreement",
        "The noun '{match_word_0}' is uncountable and takes the singular verb 'was'.",
        "SVA_UNCOUNTABLE_WERE"
    ),
    (
        r"\b(information|furniture|luggage|baggage|equipment|advice|news|knowledge|traffic|homework|research|evidence)\s+are\b",
        r"\1 is",
        "Subject-Verb Agreement",
        "The noun '{match_word_0}' is uncountable and takes the singular verb 'is'.",
        "SVA_UNCOUNTABLE_ARE"
    ),

    # 15. Modal Verb + 3rd Person / Past -> Base Form (must works -> must work)
    (
        r"\b(must|can|could|should|would|will|shall|might|may)\s+works\b",
        r"\1 work",
        "Modal Verb Agreement",
        "After the modal verb '{match_word_0}', always use the base form 'work'.",
        "MODAL_BASE_FORM"
    ),
    (
        r"\b(must|can|could|should|would|will|shall|might|may)\s+goes\b",
        r"\1 go",
        "Modal Verb Agreement",
        "After the modal verb '{match_word_0}', always use the base form 'go'.",
        "MODAL_BASE_FORM"
    ),
    (
        r"\b(must|can|could|should|would|will|shall|might|may)\s+went\b",
        r"\1 go",
        "Modal Verb Agreement",
        "After the modal verb '{match_word_0}', always use the base form 'go', not the past tense.",
        "MODAL_BASE_FORM"
    ),

    # 16. Phrasing Tweaks & Style
    (
        r"\b(in|at|to)\s+the\s+college\b",
        r"\1 college",
        "Preposition & Style",
        "Idiomatic phrasing is '{match_word_0} college' when referring to attending as an institution.",
        "STYLE_GO_TO_COLLEGE"
    ),
    (
        r"\breturned\s+to\s+(?:our\s+)?home\b",
        r"returned home",
        "Preposition & Style",
        "Idiomatic phrasing is 'returned home' without the preposition 'to'.",
        "STYLE_RETURN_HOME"
    ),
]


UNCOUNTABLE_NOUNS = {
    'information', 'advice', 'furniture', 'luggage', 'baggage',
    'equipment', 'news', 'knowledge', 'traffic', 'homework',
    'research', 'evidence'
}

MODAL_AUXILIARIES = {
    'must', 'can', 'could', 'should', 'would', 'will', 'shall', 'may', 'might', 'ought'
}

IRREGULAR_BASE_FROM_PAST = {
    'understood': 'understand', 'went': 'go', 'saw': 'see', 'wrote': 'write',
    'played': 'play', 'knew': 'know', 'came': 'come', 'took': 'take',
    'made': 'make', 'thought': 'think', 'felt': 'feel', 'heard': 'hear',
    'got': 'get', 'found': 'find', 'gave': 'give', 'told': 'tell',
    'became': 'become', 'left': 'leave', 'spoke': 'speak', 'worked': 'work'
}

PAST_IRREGULAR_VERBS = {
    'go': 'went', 'goes': 'went', 'see': 'saw', 'sees': 'saw', 'come': 'came',
    'comes': 'came', 'do': 'did', 'does': 'did', 'have': 'had', 'has': 'had',
    'is': 'was', 'are': 'were', 'take': 'took', 'takes': 'took', 'make': 'made',
    'makes': 'made', 'write': 'wrote', 'writes': 'wrote', 'give': 'gave',
    'gives': 'gave', 'find': 'found', 'finds': 'found', 'eat': 'ate', 'eats': 'ate',
    'buy': 'bought', 'buys': 'bought', 'bring': 'brought', 'brings': 'brought',
    'run': 'ran', 'runs': 'ran', 'meet': 'met', 'meets': 'met', 'speak': 'spoke',
    'speaks': 'spoke', 'tell': 'told', 'tells': 'told', 'get': 'got', 'gets': 'got'
}

PLURAL_PRESENT_VERBS = {
    'goes': 'go', 'is': 'are', 'has': 'have', 'does': 'do'
}


def check_with_spacy_linguistics(text: str, existing_errors: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Applies dependency and morphological linguistic validation via spaCy.
    Detects past-tense context mismatches, modal verb rules, subject pronoun case,
    and subject-verb agreement (including uncountable nouns and singular nouns with were).
    """
    try:
        from src.pos_tagger import get_spacy_nlp
        nlp = get_spacy_nlp()
        if nlp is None:
            return existing_errors
        doc = nlp(text)
    except Exception as e:
        logger.warning(f"spaCy linguistic check skipped: {e}")
        return existing_errors

    detected = list(existing_errors)

    def is_overlapping(start: int, end: int) -> bool:
        return any(
            not (end <= err["offset"] or start >= err["offset"] + err["length"])
            for err in detected
        )

    for sent in doc.sents:
        # Check past-time context scoped per sentence
        time_words = {'yesterday', 'ago', 'earlier', 'previously'}
        sent_has_past_context = any(
            t.text.lower() in time_words or
            (t.text.lower() == 'last' and t.head.pos_ in ('NOUN', 'PROPN'))
            for t in sent
        )

        for i, token in enumerate(sent):
            # 1. Modal verbs + main verb: must works -> must work!
            if token.pos_ in ('VERB', 'AUX'):
                modal_aux = next((c for c in token.children if c.dep_ == 'aux' and (c.tag_ == 'MD' or c.text.lower() in MODAL_AUXILIARIES)), None)
                if modal_aux is not None:
                    # After a modal auxiliary, verb must be in base form
                    if token.tag_ not in ('VB',) and token.text.lower() != token.lemma_.lower():
                        start = token.idx
                        end = token.idx + len(token.text)
                        base_form = token.lemma_.lower()
                        if not is_overlapping(start, end):
                            detected.append({
                                "original": token.text,
                                "suggestion": base_form,
                                "category": "Modal Verb Agreement",
                                "message": f"After the modal verb '{modal_aux.text}', always use the base form '{base_form}', not '{token.text}'.",
                                "rule_id": "MODAL_BASE_FORM",
                                "offset": start,
                                "length": len(token.text)
                            })
                    continue  # Do NOT apply past-tense or other tense shifts to modal-governed verbs!

            # 2. Singular noun / uncountable subject + were: The speaker were -> The speaker was
            if token.text.lower() == 'were':
                subj = next((c for c in token.children if c.dep_ == 'nsubj'), None)
                if subj is None and token.dep_ == 'aux' and token.head:
                    subj = next((c for c in token.head.children if c.dep_ == 'nsubj'), None)
                if subj is not None:
                    is_singular_noun = subj.tag_ == 'NN' and not any(c.dep_ == 'conj' for c in subj.children)
                    is_uncountable = subj.text.lower() in UNCOUNTABLE_NOUNS
                    is_singular_pron = subj.tag_ == 'PRP' and subj.text.lower() in ('he', 'she', 'it')
                    if is_singular_noun or is_uncountable or is_singular_pron:
                        start = token.idx
                        end = token.idx + len(token.text)
                        if not is_overlapping(start, end):
                            detected.append({
                                "original": token.text,
                                "suggestion": "was",
                                "category": "Subject-Verb Agreement",
                                "message": f"The singular subject '{subj.text}' requires the singular verb 'was'.",
                                "rule_id": "SVA_SINGULAR_WERE",
                                "offset": start,
                                "length": len(token.text)
                            })
                            continue

            # 3. Auxiliary did/didn't + past tense: didn't understood -> didn't understand
            if token.pos_ in ('VERB', 'AUX'):
                did_aux = next((c for c in token.children if c.dep_ == 'aux' and c.text.lower() in ('did', "didn't")), None)
                if did_aux is not None:
                    if token.tag_ in ('VBD', 'VBN') or token.text.lower() in IRREGULAR_BASE_FROM_PAST:
                        start = token.idx
                        end = token.idx + len(token.text)
                        base_form = IRREGULAR_BASE_FROM_PAST.get(token.text.lower(), token.lemma_.lower())
                        if not is_overlapping(start, end):
                            detected.append({
                                "original": token.text,
                                "suggestion": base_form,
                                "category": "Incorrect Verb Form",
                                "message": f"The auxiliary '{did_aux.text}' must be followed by the base form '{base_form}'.",
                                "rule_id": "VERB_FORM_DID_BASE",
                                "offset": start,
                                "length": len(token.text)
                            })
                            continue

            # 4. Preposition 'for' + bare verb
            if token.text.lower() == 'for' and i + 1 < len(sent):
                nxt = sent[i + 1]
                if nxt.tag_ == 'VB' or (nxt.pos_ == 'VERB' and 'VerbForm=Inf' in nxt.morph):
                    start = token.idx
                    end = nxt.idx + len(nxt.text)
                    span = text[start:end]
                    sugg = f"to {nxt.text}"
                    if not is_overlapping(start, end):
                        detected.append({
                            "original": span,
                            "suggestion": sugg,
                            "category": "Preposition & Verb Form",
                            "message": f"The preposition 'for' cannot be followed by the base verb '{nxt.text}'. Use the infinitive '{sugg}' to express purpose.",
                            "rule_id": "PREP_FOR_BASE_VERB",
                            "offset": start,
                            "length": len(span)
                        })

            # 5. Accusative pronoun in subject role (e.g. 'me and my friend')
            if token.dep_ == 'nsubj' and 'Case=Acc' in token.morph:
                if i + 2 < len(sent) and sent[i + 1].text.lower() == 'and':
                    conj_token = sent[i + 2]
                    end_token = conj_token
                    if conj_token.text.lower() in ('my', 'the', 'our', 'his', 'her') and i + 3 < len(sent):
                        end_token = sent[i + 3]
                    start = token.idx
                    end = end_token.idx + len(end_token.text)
                    span = text[start:end]
                    conj_phrase = text[sent[i + 2].idx:end]
                    sugg = f"{conj_phrase} and I"
                    if span[0].isupper():
                        sugg = sugg[0].upper() + sugg[1:]
                    if not is_overlapping(start, end):
                        detected.append({
                            "original": span,
                            "suggestion": sugg,
                            "category": "Pronoun Case",
                            "message": f"Use the nominative pronoun 'I' instead of objective 'me' in a compound subject ('{sugg}').",
                            "rule_id": "PRONOUN_CASE_COMPOUND",
                            "offset": start,
                            "length": len(span)
                        })
                else:
                    acc_to_nom = {'me': 'I', 'him': 'he', 'her': 'she', 'us': 'we', 'them': 'they'}
                    nom = acc_to_nom.get(token.text.lower(), 'I')
                    if token.text.isupper() or token.text[0].isupper():
                        nom = nom.capitalize()
                    start = token.idx
                    end = token.idx + len(token.text)
                    if not is_overlapping(start, end):
                        detected.append({
                            "original": token.text,
                            "suggestion": nom,
                            "category": "Pronoun Case",
                            "message": f"The objective pronoun '{token.text}' cannot be the subject of a clause. Use '{nom}'.",
                            "rule_id": "PRONOUN_CASE_SINGLE",
                            "offset": start,
                            "length": len(token.text)
                        })

            # 6. Verb Tense & Agreement
            if token.pos_ in ('VERB', 'AUX'):
                start = token.idx
                end = token.idx + len(token.text)
                if not is_overlapping(start, end):
                    # Skip verbs in infinitive clauses governed by 'to' or 'for'
                    if any(child.dep_ in ('mark', 'aux') and child.text.lower() in ('to', 'for') for child in token.children):
                        continue
                    if token.dep_ == 'advcl' and token.head.pos_ in ('VERB', 'AUX'):
                        if any(t.text.lower() in ('to', 'for') and t.head == token for t in sent):
                            continue
                    # Skip modal-governed verbs
                    if any(c.dep_ == 'aux' and (c.tag_ == 'MD' or c.text.lower() in MODAL_AUXILIARIES) for c in token.children):
                        continue

                    # Case A: Past Context + Present Verb (e.g. 'Yesterday ... goes')
                    if sent_has_past_context and token.tag_ in ('VBZ', 'VBP', 'VB') and token.dep_ in ('ROOT', 'advcl', 'conj', 'ccomp'):
                        lemma = token.lemma_.lower()
                        past_sugg = PAST_IRREGULAR_VERBS.get(token.text.lower(), PAST_IRREGULAR_VERBS.get(lemma, lemma + 'ed'))
                        detected.append({
                            "original": token.text,
                            "suggestion": past_sugg,
                            "category": "Verb Tense",
                            "message": f"The past-time context requires the past tense '{past_sugg}' instead of present tense '{token.text}'.",
                            "rule_id": "TENSE_PAST_CONTEXT",
                            "offset": start,
                            "length": len(token.text)
                        })
                    # Case B: Compound Subject (plural) with 3rd-person singular verb (VBZ)
                    elif token.tag_ == 'VBZ':
                        subjects = [child for child in token.children if child.dep_ == 'nsubj']
                        is_compound = any(any(c.dep_ == 'conj' for c in subj.children) for subj in subjects)
                        if is_compound:
                            plur_sugg = PLURAL_PRESENT_VERBS.get(token.text.lower(), token.lemma_.lower())
                            detected.append({
                                "original": token.text,
                                "suggestion": plur_sugg,
                                "category": "Subject-Verb Agreement",
                                "message": f"Compound subjects are plural and require the base/plural verb '{plur_sugg}' instead of singular '{token.text}'.",
                                "rule_id": "SVA_COMPOUND_PLURAL",
                                "offset": start,
                                "length": len(token.text)
                            })

    return detected


def filter_non_overlapping_errors(errors: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Sorts errors by start offset (longer span first on ties) and filters out any
    subsequent error that overlaps with an already accepted span.
    Guarantees strictly disjoint intervals [start, start + length) to prevent character corruption.
    """
    if not errors:
        return []
    sorted_errs = sorted(errors, key=lambda x: (x["offset"], -x["length"]))
    filtered = []
    last_end = -1
    for err in sorted_errs:
        start = err["offset"]
        end = start + err["length"]
        if start >= last_end:
            filtered.append(err)
            last_end = end
    return filtered


def check_with_fallback_rules(text: str) -> Dict[str, Any]:
    """
    Applies rule-based grammar, spelling, and agreement checks.
    Guaranteed deterministic, offline, and zero-dependency execution.
    """
    if not text or not text.strip():
        return {
            "original_text": text,
            "corrected_text": text,
            "errors": [],
            "engine_used": "Rule-Based Offline Engine"
        }

    detected_errors = []

    # Apply each regex rule and record detections
    for pattern, replacement, category, expl_template, rule_id in FALLBACK_RULES:
        for match in re.finditer(pattern, text):
            matched_str = match.group(0)
            words = matched_str.split()
            word_0 = words[0] if words else matched_str
            word_1 = words[1] if len(words) > 1 else ""

            # Compute proposed replacement
            suggested = re.sub(pattern, replacement, matched_str)

            # Preserve capitalization of original match
            if matched_str[0].isupper() and suggested and suggested[0].islower():
                suggested = suggested[0].upper() + suggested[1:]

            explanation = expl_template.format(
                match=matched_str,
                match_word_0=word_0,
                match_word_1=word_1,
                suggestion=suggested
            )

            detected_errors.append({
                "original": matched_str,
                "suggestion": suggested,
                "category": category,
                "message": explanation,
                "rule_id": rule_id,
                "offset": match.start(),
                "length": len(matched_str)
            })

    # Apply linguistic NLP validation (tense, compound subject case & agreement)
    detected_errors = check_with_spacy_linguistics(text, detected_errors)

    # Apply strict non-overlapping interval filtering to prevent text corruption
    detected_errors = filter_non_overlapping_errors(detected_errors)

    # Reconstruct corrected text safely from back to front to preserve offsets
    corrected_chars = list(text)
    for err in reversed(detected_errors):
        start = err["offset"]
        end = start + err["length"]
        corrected_chars[start:end] = list(err["suggestion"])

    corrected_text = "".join(corrected_chars)

    # Sentence-initial capitalization check
    sentences = re.split(r'([.!?]\s+)', corrected_text)
    capitalized_sentences = []
    for s in sentences:
        if s and s[0].isalpha() and s[0].islower():
            capitalized_sentences.append(s[0].upper() + s[1:])
        else:
            capitalized_sentences.append(s)
    corrected_text = "".join(capitalized_sentences)

    return {
        "original_text": text,
        "corrected_text": corrected_text,
        "errors": detected_errors,
        "engine_used": "Rule-Based Offline Engine"
    }


def get_languagetool_instance(remote: bool = False):
    """
    Initializes language_tool_python.
    Prefers local, with fallback to remote if permitted.
    """
    global _LT_INSTANCE, _LT_INIT_ATTEMPTED, _LT_MODE_USED
    if _LT_INSTANCE is not None:
        return _LT_INSTANCE, _LT_MODE_USED
    if _LT_INIT_ATTEMPTED:
        return None, "offline_rules"

    _LT_INIT_ATTEMPTED = True

    try:
        import language_tool_python

        if remote:
            try:
                # Use official public server with privacy acknowledgment
                _LT_INSTANCE = language_tool_python.LanguageToolPublicAPI('en-US')
                _LT_MODE_USED = "LanguageTool Public API"
                return _LT_INSTANCE, _LT_MODE_USED
            except Exception as e:
                logger.warning(f"Failed to connect to LanguageTool Public API: {e}")

        # Attempt local server
        try:
            _LT_INSTANCE = language_tool_python.LanguageTool('en-US')
            _LT_MODE_USED = "LanguageTool Local Server"
            return _LT_INSTANCE, _LT_MODE_USED
        except Exception as e:
            logger.warning(f"Local LanguageTool initialization failed: {e}")
            _LT_MODE_USED = "offline_rules"
            return None, "offline_rules"

    except ImportError:
        logger.warning("language_tool_python package is not installed.")
        _LT_MODE_USED = "offline_rules"
        return None, "offline_rules"


def check_with_languagetool(text: str, allow_remote: bool = False) -> Optional[Dict[str, Any]]:
    """
    Checks text with LanguageTool and maps matches to structured error dicts.
    """
    lt, mode = get_languagetool_instance(remote=allow_remote)
    if lt is None:
        return None

    try:
        matches = lt.check(text)
        errors = []

        for m in matches:
            original = text[m.offset:m.offset + m.errorLength]
            suggestion = m.replacements[0] if m.replacements else original

            # Categorize error rule
            rule_id = getattr(m, 'ruleId', 'UNKNOWN')
            category = getattr(m, 'category', 'Grammar')
            if not category or category == 'None':
                if 'SPELL' in rule_id or 'MORFOLOGIK' in rule_id:
                    category = 'Spelling'
                elif 'AGREEMENT' in rule_id:
                    category = 'Subject-Verb Agreement'
                elif 'PUNCTUATION' in rule_id or 'COMMA' in rule_id:
                    category = 'Punctuation'
                else:
                    category = 'Grammar'

            errors.append({
                "original": original,
                "suggestion": suggestion,
                "category": category,
                "message": m.message,
                "rule_id": rule_id,
                "offset": m.offset,
                "length": m.errorLength
            })

        corrected_text = lt.correct(text)

        return {
            "original_text": text,
            "corrected_text": corrected_text,
            "errors": errors,
            "engine_used": mode
        }
    except Exception as e:
        logger.error(f"Error during LanguageTool check: {e}")
        return None


def check_grammar(text: str, engine_preference: str = "auto", allow_remote: bool = False) -> Dict[str, Any]:
    """
    Main entry point for grammar and spelling analysis.

    Args:
        text: String containing the sentence or paragraph to check.
        engine_preference: 'auto', 'languagetool', or 'rules'.
        allow_remote: If True and local LanguageTool is unavailable, uses public API.

    Returns:
        Structured dictionary matching CogniLearn schema:
        {
            "original_text": str,
            "corrected_text": str,
            "errors": List[Dict],
            "engine_used": str
        }
    """
    if not text or not text.strip():
        return {
            "original_text": text,
            "corrected_text": text,
            "errors": [],
            "engine_used": "None"
        }

    # 1. If rule-based engine is explicitly requested
    if engine_preference.lower() == "rules":
        return check_with_fallback_rules(text)

    # 2. Try LanguageTool if auto or languagetool requested
    if engine_preference.lower() in ("auto", "languagetool"):
        lt_result = check_with_languagetool(text, allow_remote=allow_remote)
        if lt_result is not None:
            # If LanguageTool returned errors or verified clean, return result
            return lt_result

    # 3. Fallback to rule engine
    fallback_res = check_with_fallback_rules(text)
    return fallback_res


def generate_corrected_text(text: str, errors: Optional[List[Dict[str, Any]]] = None) -> str:
    """
    Generates corrected text given the original text and an optional error list.
    If no error list is provided, checks and corrects the text automatically.
    """
    if not text:
        return ""
    if errors is None:
        result = check_grammar(text)
        return result["corrected_text"]

    # Ensure strictly disjoint intervals before right-to-left splicing
    clean_errors = filter_non_overlapping_errors(errors)

    # Reconstruct text applying error replacements from right to left
    sorted_errors = sorted(clean_errors, key=lambda x: x["offset"], reverse=True)
    text_chars = list(text)
    for err in sorted_errors:
        start = err["offset"]
        end = start + err["length"]
        suggestion = err.get("suggestion", "")
        text_chars[start:end] = list(suggestion)

    return "".join(text_chars)
