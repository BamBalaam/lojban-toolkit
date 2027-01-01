import json

import pytest

from grammar_parser import Gentufa
from visitor import GentufaVisitor
from visualisation import render_html


def test_reader_preserves_structure():
    text = "mi klama .i la .ian. cu sutra tavla .i xy. zei kantu"
    visitor = GentufaVisitor(Gentufa().get_parsed_text(text))
    page = render_html(json.loads(visitor.get_json_output()))
    assert page.count("<section ") == 3
    assert page.count("<button ") == 8
    assert page.count("<template>") == 8
    assert 'class="tanru"' in page
    assert "xy. zei kantu" in page
    assert "x<sub>5</sub>" in page
    assert page.index("Sentence 01") < page.index("Sentence 02") < page.index("Sentence 03")
    assert 'data-kind="cmene"' in page


def test_visitor_strings_are_escaped():
    word = "<em>word</em>"
    entry = {"type": "a&b", "definition": "<b>example</b> $x_{1}$", "sumti": ["<x>"]}
    page = render_html({"text": word, "sentences": [{"segments": [{word: entry}]}]})
    assert word not in page
    assert "&lt;em&gt;word&lt;/em&gt;" in page
    assert 'data-kind="a&amp;b"' in page
    assert "&lt;b&gt;example&lt;/b&gt; <var>x<sub>1</sub></var>" in page
    assert "&lt;x&gt;" in page


def test_untagged_segments_report_a_clear_error():
    with pytest.raises(ValueError, match="tagged word"):
        render_html({"text": "mi", "sentences": [{"segments": [None]}]})
