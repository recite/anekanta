import re

import pytest

from anekanta.extract import find_passages
from anekanta.matching import author_year_pattern


@pytest.mark.parametrize(
    "citation",
    [
        "Chattopadhyay and Duflo (2004)",
        "(Chattopadhyay & Duflo, 2004)",
        "(Chattopad-\nhyay and Duflo 2004b)",
    ],
)
def test_pair_search_keeps_original_passage(citation):
    pattern = re.compile(
        author_year_pattern("Chattopadhyay", "2004", "Duflo"), re.IGNORECASE
    )
    sentence = f"See {citation} for the road results."
    (passage,) = find_passages("Title\f" + sentence, pattern)
    assert passage["quote"] == " ".join(sentence.split())
    assert passage["location"] == {"pdf_page": 2}
    assert passage["review"] == "unchecked"


def test_pair_search_requires_both_names_and_the_year():
    pattern = re.compile(
        author_year_pattern("Chattopadhyay", "2004", "Duflo"), re.IGNORECASE
    )
    for citation in [
        "Chattopadhyay (2004)",
        "Duflo and Chattopadhyay (2004)",
        "Chattopadhyay and Duflo (2003)",
        "Chattopadhyay and Duflo (20040)",
    ]:
        assert not pattern.search(citation)


@pytest.mark.parametrize(
    "citation",
    [
        "Iyengar (2012)",
        "Iyengar et al. (2012)",
        "Iyengar et al.\n(2012: 405)",
        "(Iyengar et al., 2012)",
        "Iyengar et al. 2012",
        "Iyengar 2012b",
    ],
)
def test_single_search_keeps_original_passage(citation):
    pattern = re.compile(author_year_pattern("Iyengar", "2012"), re.IGNORECASE)
    sentence = f"See {citation} for details."
    (passage,) = find_passages("Title\f" + sentence, pattern)
    assert passage["quote"] == " ".join(sentence.split())
    assert passage["id"] == f"p2-char{sentence.index('Iyengar')}"


def test_single_search_requires_surname_and_year_boundaries():
    pattern = re.compile(author_year_pattern("Iyengar", "2012"), re.IGNORECASE)
    for citation in ["NotIyengar (2012)", "Iyengar (20120)", "Iyengar 20120"]:
        assert not pattern.search(citation)


@pytest.mark.parametrize(
    "citation",
    ["Smith\u2019s (2020)", "Smith and Jones's (2020)", "St. John and Jones (2020)"],
)
def test_narrative_names_and_sentence_boundaries(citation):
    first = "St. John" if citation.startswith("St.") else "Smith"
    second = "Jones" if "Jones" in citation else None
    pattern = re.compile(author_year_pattern(first, "2020", second), re.IGNORECASE)
    sentence = f"See e.g. {citation} for details."
    (passage,) = find_passages("They help. " + sentence, pattern)
    assert passage["quote"] == sentence.replace("\u2019", "'")
