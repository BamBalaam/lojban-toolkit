"""Render GentufaVisitor output as a self-contained, offline HTML document."""

import re
from html import escape
from pathlib import Path
from string import Template


def _format_places(text):
    """Render simple dictionary place markers, leaving other notation as text."""
    return re.sub(r"\$([a-zA-Z]+)_\{(\d+)\}\$", r"<var>\1<sub>\2</sub></var>", escape(text))


def _entry(segment):
    if not isinstance(segment, dict) or len(segment) != 1:
        raise ValueError("Expected a tagged word in the visitor output")
    (word, entry), = segment.items()
    kind = entry["type"]
    category = kind.split(" / ")[0]
    label = entry.get("compound", word)
    places = " ".join(_format_places(arg) for arg in entry.get("sumti", []))
    details = f'<p class="type">{escape(kind)}</p><p>{_format_places(entry["definition"])}</p>'
    if places:
        details += f'<p class="places">Places &nbsp; {places}</p>'
    return (
        f'<button type="button" data-kind="{escape(category)}" aria-pressed="false">'
        f'<b lang="jbo">{escape(label)}</b><span>{escape(category)}</span></button>'
        f'<template>{details}</template>'
    )


def _segment(segment):
    if isinstance(segment, list):
        words = "".join(_segment(part) for part in segment)
        return f'<div class="tanru" role="group" aria-label="tanru">{words}</div>'
    return _entry(segment)


def render_html(output):
    """Return a reader for a get_output() result or decoded visitor JSON."""
    sections = []
    for index, sentence in enumerate(output["sentences"], 1):
        tokens = "".join(_segment(segment) for segment in sentence["segments"])
        sections.append(
            f'<section aria-label="Sentence {index}">'
            f'<h2>Sentence {index:02}</h2>'
            f'<div class="words">{tokens}</div>'
            '<div class="detail" aria-live="polite"></div></section>'
        )
    template = Path(__file__).with_name("reader.html").read_text(encoding="utf-8")
    return Template(template).substitute(text=escape(output["text"]), sections="".join(sections))
