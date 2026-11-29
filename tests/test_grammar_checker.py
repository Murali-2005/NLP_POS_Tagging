"""
Tests for GrammAI Grammar Checker Module
Verifies detection and correction for all core academic test cases.
"""

import pytest
from src.grammar_checker import check_grammar, generate_corrected_text


def test_subject_verb_agreement_primary_example():
    input_text = "She go to college every day. They is playing cricket."
    res = check_grammar(input_text)
    
    assert len(res["errors"]) >= 2
    corrected = res["corrected_text"]
    assert "She goes to college every day." in corrected
    assert "They are playing cricket." in corrected


def test_she_go_to_school():
    input_text = "She go to school."
    res = check_grammar(input_text)
    assert len(res["errors"]) >= 1
    assert "She goes to school." in res["corrected_text"]


def test_they_is_playing_football():
    input_text = "They is playing football."
    res = check_grammar(input_text)
    assert len(res["errors"]) >= 1
    assert "They are playing football." in res["corrected_text"]


def test_he_have_and_i_has():
    res1 = check_grammar("He have two brothers.")
    assert "He has two brothers." in res1["corrected_text"]
    
    res2 = check_grammar("I has one sister.")
    assert "I have one sister." in res2["corrected_text"]


def test_he_dont():
    res = check_grammar("He don't know the answer.")
    assert "He doesn't know the answer." in res["corrected_text"]


def test_clean_sentences_have_no_errors():
    clean_1 = "The intelligent student completed the assignment quickly."
    res1 = check_grammar(clean_1)
    assert len(res1["errors"]) == 0
    assert res1["corrected_text"] == clean_1
    
    clean_2 = "I have completed my assignment."
    res2 = check_grammar(clean_2)
    assert len(res2["errors"]) == 0
    assert res2["corrected_text"] == clean_2


def test_empty_input_handling():
    res = check_grammar("")
    assert res["errors"] == []
    assert res["corrected_text"] == ""
    
    res_none = check_grammar("   ")
    assert res_none["errors"] == []


def test_generate_corrected_text():
    orig = "She go to school."
    corr = generate_corrected_text(orig)
    assert corr == "She goes to school."


def test_compound_subject_past_tense_and_preposition():
    text = "Yesterday, me and my friend goes to the college for attend a seminar."
    res = check_grammar(text)
    assert len(res["errors"]) >= 3
    assert "my friend and I" in res["corrected_text"]
    assert "went" in res["corrected_text"]
    assert "to attend" in res["corrected_text"]
    assert "to college" in res["corrected_text"]


def test_user_reported_grammar_fixes():
    # 1. Modal verb + base form
    res_modal = check_grammar("We must works hard.")
    assert "We must work hard." in res_modal["corrected_text"]

    # 2. Singular subject + were
    res_speaker = check_grammar("The speaker were giving a lecture.")
    assert "The speaker was giving a lecture." in res_speaker["corrected_text"]

    # 3. Uncountable noun + were
    res_info = check_grammar("Some information were very helpful.")
    assert "Some information was very helpful." in res_info["corrected_text"]

    # 4. Article with uncountable noun & consonant-y sound
    res_advice = check_grammar("He gave an useful advice.")
    assert "He gave useful advice." in res_advice["corrected_text"]

    # 5. told that -> said that
    res_told = check_grammar("He told that we should arrive on time.")
    assert "He said that we should arrive on time." in res_told["corrected_text"]

    # 6. to success -> to succeed
    res_succ = check_grammar("We worked hard to success.")
    assert "We worked hard to succeed." in res_succ["corrected_text"]

    # 7. didn't understood -> didn't understand
    res_did = check_grammar("I didn't understood everything.")
    assert "I didn't understand everything." in res_did["corrected_text"]

    # 8. I am agree -> I agree
    res_agree = check_grammar("I am agree with his points.")
    assert "I agree with his points." in res_agree["corrected_text"]

    # 9. discussed about -> discussed
    res_disc = check_grammar("He discussed about the topic.")
    assert "He discussed the topic." in res_disc["corrected_text"]

    # 10. returned to our home -> returned home
    res_home = check_grammar("Afterward, we returned to our home.")
    assert "Afterward, we returned home." in res_home["corrected_text"]


