import pytest

from dictionary import Jbovlaste
from grammar_parser import Gentufa
from visitor import GentufaVisitor


@pytest.fixture(scope="module")
def parser():
    return Gentufa()


@pytest.mark.parametrize("pause", ["", "."])
def test_ui1_series(parser, pause):
    words = """a'a a'e a'i ai a'o a'u au e'a e'e e'i ei e'o e'u
               i'a ia i'e ie i'i ii i'o io i'u iu o'a o'e o'i oi o'o o'u
               u'a ua u'e ue u'i ui u'o uo u'u uu""".split()
    text = " ".join(pause + word for word in words)
    tree = parser.get_parsed_text(text)
    segments = GentufaVisitor(tree).get_output()["sentences"][0]["segments"]
    dictionary = Jbovlaste()
    assert len(segments) == len(words)
    for word, segment in zip(words, segments):
        entry = segment[pause + word]
        assert "UI" in entry["type"]
        assert entry["definition"] == dictionary.get_word_struct(word)["definition"]


def test_separator_name_and_attitudinals(parser):
    text = ".ie la .ian. klama .i .ei do stali .ui"
    first, second = GentufaVisitor(parser.get_parsed_text(text)).get_output()["sentences"]
    assert first["segments"][2][".ian."]["type"] == "cmene"
    for segment, word in [(first["segments"][0], ".ie"),
                          (second["segments"][0], ".ei"),
                          (second["segments"][-1], ".ui")]:
        assert "attitudinal" in segment[word]["type"]
