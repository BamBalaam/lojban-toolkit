import json

import pytest

from grammar_parser import Gentufa
from visitor import GentufaVisitor


@pytest.fixture(scope="module")
def parser():
    return Gentufa()


@pytest.mark.parametrize(
    "word, letter",
    [
        (".y'y", "'"),
        *((f".{v}bu", v) for v in "aeiou"),
        *((f"{c}y.", c) for c in "bcdfgjklmnprstvxz"),
        ("ybu.", "y"),
    ],
)
def test_letteral_in_second_sentence(parser, word, letter):
    text = f"mi klama .i {word}\tstali"
    result = json.loads(GentufaVisitor(parser.get_parsed_text(text)).get_json_output())
    first, second = result["sentences"]
    assert result["text"] == text
    assert second["segments"][0][word] == {
        "type": "cmavo / selma'o BY",
        "definition": f"letteral for {letter}",
    }


@pytest.mark.parametrize("word, meaning", [("ba'e", "emphasize"), ("za'e", "nonce")])
def test_emphasis(parser, word, meaning):
    text = f"{word} mi klama"
    visitor = GentufaVisitor(parser.get_parsed_text(text))
    result = json.loads(visitor.get_json_output())
    marker, pronoun, predicate = result["sentences"][0]["segments"]
    assert marker[word]["type"] == "cmavo / selma'o BAhE"
    assert meaning in marker[word]["definition"]
    assert "mi" in pronoun and "klama" in predicate
