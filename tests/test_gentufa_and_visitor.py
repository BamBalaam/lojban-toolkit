import pytest

from grammar_parser import Gentufa
from visitor import GentufaVisitor
from parsimonious.exceptions import IncompleteParseError, ParseError, VisitationError

parser = Gentufa()


def test_chapter_sentences(build_test_parameters):
    chapter_number, line_number, sentence = build_test_parameters
    try:
        parse_tree = parser.get_parsed_text(sentence)
    except (IncompleteParseError, ParseError):
        pytest.fail(
            f"Parser fail - Sentence '{sentence}' (Chapter {chapter_number} - Line {line_number})"
        )
    try:
        visted_tree = GentufaVisitor(parse_tree)
        visted_tree.get_json_output()
    except (VisitationError, TypeError):
        pytest.fail(
            f"Visitor fail - Sentence '{sentence}' (Chapter {chapter_number} - Line {line_number})"
        )


@pytest.mark.parametrize(
    "text, expected",
    [
        ("mi klama .i do stali", ["mi klama", "do stali"]),
        ("mi klama .i do stali .i mi klama", ["mi klama", "do stali", "mi klama"]),
        ("la .ian. klama .i\t.ie mi klama", ["la .ian. klama", ".ie mi klama"]),
    ],
)
def test_sentence_separator(text, expected):
    output = GentufaVisitor(parser.get_parsed_text(text)).get_output()
    assert output["text"] == text
    assert [sentence["sentence"].strip() for sentence in output["sentences"]] == expected


def test_name_starting_with_i_is_still_a_cmene():
    output = GentufaVisitor(parser.get_parsed_text("la .ian. klama")).get_output()
    [sentence] = output["sentences"]
    assert sentence["segments"][1][".ian."]["type"] == "cmene"
