"""Project the syntax tree onto the toolkit's word-oriented JSON format."""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from parsimonious.exceptions import ParseError
from parsimonious.grammar import Grammar

from grammar_parser.gentufa import BRIVLA, is_word

DIGITS = ["no", "pa", "re", "ci", "vo", "mu", "xa", "ze", "bi", "so"]
UNKNOWN = "No definition in the bundled jbovlaste."


@dataclass(frozen=True)
class Word:
    category: str
    text: str
    start: int
    end: int
    boundary: bool = False
    tanru: int | None = None


def _word(node, boundary, tanru):
    """Restore spelling where Camxes consumes a pause as adjacent whitespace."""
    text, start, end = node.full_text, node.start, node.end
    category = node.expr_name
    if (
        start
        and text[start - 1] == "."
        and (category == "CMEVLA" or text[start].lower() in "aeiouy")
    ):
        start -= 1
    if category in ("CMEVLA", "BY") and text[end : end + 1] == ".":
        end += 1
    return Word(
        category,
        text[start:end],
        start,
        end,
        boundary,
        tanru if category in BRIVLA else None,
    )


def _words(root, outer=True):
    """Walk lexical nodes in order, ignoring lookaheads and elided rules."""
    stack = [(root, outer, "", None)]
    while stack:
        node, outer, parent, tanru = stack.pop()
        if node.start == node.end:
            continue
        name = node.expr_name
        if name == "zoi_body":
            opening, closing = node.children[0], node.children[-1]
            end = closing.start + len(opening.text)
            text = node.full_text
            if text[end : end + 1] == ".":
                end += 1
            yield Word(name, text[node.start : end], node.start, end)
            continue
        if name in ("zei_clause_no_pre", "bu_clause_no_pre"):
            # Indicators in the post_clause have their own entries, as in
            # "xy. zei kantu .ui". Preserve the spelling of the core.
            *core, post = node.children
            parts = [word for child in core for word in _words(child, False)]
            start, end = parts[0].start, parts[-1].end
            category = "compound" if name.startswith("zei") else "letteral"
            yield Word(category, node.full_text[start:end], start, end)
            stack.append((post, outer, name, tanru))
            continue
        if is_word(name):
            boundary = outer and (
                (name in ("I", "NIhO") and parent == name + "_pre")
                or (name == "FAhO" and parent == "FAhO_clause")
            )
            yield _word(node, boundary, tanru)
            continue
        if name == "selbri_3":
            tanru = node.start
        # Quoted or parenthetical texts, TUhE groups and corrections can all
        # contain I without starting a new top-level sentence.
        if (
            (name == "text" and node is not root)
            or name in ("statement_3", "si_clause", "su_clause")
            or name.endswith("_sa")
        ):
            outer = False
        stack.extend((child, outer, name, tanru) for child in reversed(node.children))


@lru_cache(maxsize=1)
def _gloss_rule():
    # gerna.peg contains the toolkit's short teaching glosses. Use only its
    # cmavo rule. Camxes already identified predicates and ZEI compounds.
    path = Path(__file__).resolve().parents[1] / "grammar_parser" / "gerna.peg"
    source = re.sub(r"\{\{.*?\}\}", '!""', path.read_text(encoding="utf-8"))
    return Grammar(source)["CMAVO"]


@lru_cache(maxsize=1024)
def _gloss_node(literal):
    try:
        return _gloss_rule().parse(literal + " ")
    except ParseError:
        return None


def _segment(visitor, word):
    category, literal = word.category, word.text
    if category == "CMEVLA":
        return visitor.visit_CMENE(word, [])
    if category == "compound":
        return visitor.visit_SELMAhO_ZEI(word, [])
    if category == "zoi_body":
        return {literal: {"type": "quotation", "definition": "delimited quotation"}}

    key = literal.strip(".").lower().replace(",", "").replace("h", "'")
    if category in BRIVLA:
        try:
            entry = visitor.dictionary.get_word_struct(key)
            entry["sumti"] = visitor.dictionary.get_definition_arguments(key)["args"]
        except KeyError:
            kind = "fu'ivla" if category == "fuhivla" else category
            entry = {"type": kind, "definition": UNKNOWN, "sumti": []}
        return {literal: entry}

    gloss = _gloss_node(literal)
    if gloss is not None:
        result = visitor.visit(gloss)
        if isinstance(result, dict):
            # A handful of older teaching labels differ from the reference
            # classes (e.g. mi'e belongs to COI). Prefer the grammar there.
            entry = next(iter(result.values()))
            if category == "letteral" or f"selma'o {category}" in entry["type"]:
                return result

    if category == "letteral":
        if re.fullmatch(r"[aeiou][.\s]*bu", key):
            category, key = "BY", key[0] + "bu"
        else:
            category, key = "BU", "bu"
    elif category == "BY" and re.fullmatch(r"y[.\s]*bu", key):
        key = "ybu"
    elif category == "Y":
        key = "y"
    elif category == "PA" and len(key) == 1 and key.isdigit():
        key = DIGITS[int(key)]
    try:
        definition = visitor.dictionary.get_word_struct(key)["definition"]
    except KeyError:
        definition = UNKNOWN
    kind = "cmavo" if category == "cmavo" else f"cmavo / selma'o {category}"
    return {literal: {"type": kind, "definition": definition}}


def sentences(visitor, tree):
    """Split at outer sentence links and group adjacent predicates in a tanru."""
    text = tree.full_text
    start, end = 0, len(text)
    segments = []
    previous = None
    paragraph = False
    for word in _words(tree):
        if word.boundary and word.category == "FAhO":
            end = word.end
        elif word.boundary and not (paragraph and word.category == "NIhO"):
            if segments:
                yield {
                    "sentence": text[start : word.start].strip(),
                    "segments": segments,
                }
                segments = []
            previous = None
            if word.category == "I":
                start = word.end
                paragraph = False
                continue
            start = word.start
        paragraph = word.boundary and word.category == "NIhO"
        segment = _segment(visitor, word)
        if word.tanru is not None and word.tanru == previous:
            if not isinstance(segments[-1], list):
                segments[-1] = [segments[-1]]
            segments[-1].append(segment)
        else:
            segments.append(segment)
        previous = word.tanru
    if segments:
        yield {"sentence": text[start:end].strip(), "segments": segments}
