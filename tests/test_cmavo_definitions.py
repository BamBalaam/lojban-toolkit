import pytest

from grammar_parser import Gentufa
from visitor import GentufaVisitor


@pytest.fixture(scope="module")
def parser():
    return Gentufa()


@pytest.mark.parametrize("place, vowel", enumerate("aeiou", 1))
def test_reflexive_place(parser, place, vowel):
    word = f"vo'{vowel}"
    tree = parser.get_parsed_text(f"mi klama {word}")
    entry = GentufaVisitor(tree).get_output()["sentences"][0]["segments"][-1][word]
    assert "KOhA" in entry["type"]
    assert entry["definition"] == f"Reflexive for x{place} place"


def test_inline_glosses():
    from grammar_parser.glosses import read_glosses

    grammar = """
# OTHER = "unused" _ # commented out
MI = "mi" _ # first person
FOhA5 = "fo'u" _ # Assigned pro-sumti #10
COI = "coi" '.'{0,1} _ # greetings
EOL = "EOL"
"""
    assert read_glosses(grammar) == {
        "mi": "first person",
        "fo'u": "Assigned pro-sumti #10",
        "coi": "greetings",
    }


def test_visitor_uses_grammar_glosses(parser, monkeypatch):
    from grammar_parser import glosses

    monkeypatch.setattr(glosses, "CMAVO", {**glosses.CMAVO, "mi": "first person"})
    tree = parser.get_parsed_text("coi. mi klama")
    greeting, pronoun, _ = GentufaVisitor(tree).get_output()["sentences"][0]["segments"]
    assert greeting["coi"]["definition"] == "greetings"
    assert pronoun["mi"]["definition"] == "first person"
    assert "KOhA" in pronoun["mi"]["type"]


def test_zei_keeps_the_compound(parser):
    tree = parser.get_parsed_text("xy. zei kantu")
    compound = GentufaVisitor(tree).get_output()["sentences"][0]["segments"][0]["zei"]
    assert compound["compound"] == "xy. zei kantu"
    assert compound["definition"] == "join two words to create a lujvo"


def test_literal_cmavo_have_glosses():
    import re
    from pathlib import Path

    from grammar_parser import glosses

    grammar = Path(glosses.__file__).with_name("gerna.peg").read_text(encoding="utf-8")
    words = set(re.findall(r'^\w+\s*=\s*"([^"]+)"', grammar, re.MULTILINE))
    # The sentence separator and parser sentinel never become word segments.
    assert words - {"EOL", ".i"} == set(glosses.CMAVO)
