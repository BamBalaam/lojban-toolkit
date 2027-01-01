"""The reader and JSON API use surface forms and top-level sentence boundaries."""

import json

import pytest
from parsimonious.exceptions import ParseError

from dictionary import Jbovlaste
from grammar_parser import Gentufa
from visitor import GentufaVisitor


@pytest.fixture(scope="module")
def parser():
    return Gentufa()


def analyse(parser, text):
    tree = parser.get_parsed_text(text, strict=True)
    output = json.loads(GentufaVisitor(tree).get_json_output())
    assert output["text"] == text
    return output["sentences"]


@pytest.mark.parametrize(
    "first",
    [
        "zo .i",
        "lo'u .i le'u",
        "mi cusku lu mi klama .i do stali li'u",
        "mi tavla to ti gerku .i ti mlatu toi do",
        "tu'e mi klama .i do stali tu'u",
        "mi .i si do klama",
        ".ibu stali",
        "zo fa'o cu valsi",
    ],
)
def test_only_outer_links_split_sentences(parser, first):
    first_sentence, second = analyse(parser, first + " .i .ui mi klama")
    assert first_sentence["sentence"] == first
    assert second["sentence"] == ".ui mi klama"
    assert ".ui" in second["segments"][0]


def test_paragraph_and_joined_sentence_link(parser):
    text = "mi klama .ibabo do tavla ni'o ni'o ti gerku"
    sentences = analyse(parser, text)
    assert [s["sentence"] for s in sentences] == [
        "mi klama",
        "babo do tavla",
        "ni'o ni'o ti gerku",
    ]
    assert [next(iter(word)) for word in sentences[1]["segments"]] == [
        "ba",
        "bo",
        "do",
        "tavla",
    ]


def test_delimited_quotes_keep_foreign_text_and_local_delimiters(parser):
    text = "mi cusku zoi gy. EOL .i 你好! .gy. .i do cusku la'o by. A gy B .by."
    first, second = analyse(parser, text)
    assert first["sentence"] == "mi cusku zoi gy. EOL .i 你好! .gy."
    assert first["segments"][-1]["gy. EOL .i 你好! .gy."]["type"] == "quotation"
    assert second["segments"][-1]["by. A gy B .by."]["type"] == "quotation"
    with pytest.raises(ParseError):
        parser.get_parsed_text("zoi gy. oops .by.", strict=True)
    assert analyse(parser, "zoi by. .by.")[0]["segments"][-1]["by. .by."]


def test_end_of_text_ignores_remaining_lines(parser):
    [sentence] = analyse(parser, "mi klama fa'o outside\n.i do stali")
    assert sentence["sentence"] == "mi klama fa'o"
    assert len(sentence["segments"]) == 3


def test_compounds_and_following_indicators(parser):
    [sentence] = analyse(parser, "xy. zei kantu .ui")
    compound, indicator = sentence["segments"]
    assert compound["zei"]["compound"] == "xy. zei kantu"
    assert "attitudinal" in indicator[".ui"]["type"]


def test_joined_words_digits_and_capitalization(parser):
    first, second = analyse(parser, "coi rodo .i li 12 du li pa re")
    assert [next(iter(w)) for w in first["segments"]] == ["coi", "ro", "do"]
    for numeral, word, segment in zip("12", ("pa", "re"), second["segments"][1:3]):
        assert "PA" in segment[numeral]["type"]
        assert (
            segment[numeral]["definition"]
            == Jbovlaste().get_word_struct(word)["definition"]
        )
    [sentence] = analyse(parser, "mi KLAma")
    predicate = sentence["segments"][1]["KLAma"]
    assert predicate["type"] == "gismu"
    assert len(predicate["sumti"]) == 5


def test_predicate_morphology_does_not_require_a_dictionary_entry(parser):
    [sentence] = analyse(parser, "mi brodazda")
    predicate = sentence["segments"][1]["brodazda"]
    assert predicate["type"] == "lujvo"
    assert predicate["sumti"] == []


def test_adjacent_predicates_in_different_roles_do_not_form_a_tanru(parser):
    [sentence] = analyse(parser, "zo gerku sutra tavla")
    marker, quoted, predicates = sentence["segments"]
    assert "zo" in marker and "gerku" in quoted
    assert [next(iter(w)) for w in predicates] == ["sutra", "tavla"]
