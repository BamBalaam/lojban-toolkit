"""Parse Lojban with the Camxes grammar and Parsimonious."""

import argparse
import re
import sys
from functools import lru_cache
from pathlib import Path

from parsimonious.exceptions import ParseError
from parsimonious.expressions import IN_PROGRESS
from parsimonious.grammar import Grammar

BRIVLA = {"gismu", "lujvo", "fuhivla"}


@lru_cache(maxsize=1024)
def is_word(name):
    """Return whether a Camxes production identifies a single word."""
    if name in BRIVLA or name == "cmavo":
        return True
    # Uppercase names are selma'o or CMEVLA, except for the two wrappers
    # and end-of-input. The lowercase h represents an apostrophe.
    return name not in ("CMAVO", "BRIVLA", "EOF") and bool(
        re.fullmatch("[A-Z][A-Zh]*", name)
    )


def _zoi_body(text, pos, cache, error, grammar):
    """Match a ZOI quote using its first word as a local closing delimiter.

    A PEG cannot compare two arbitrary strings. Delegate tokenization to the
    grammar, keeping the delimiter local to this attempt even on backtracking.
    """
    opening = grammar["zoi_open"].match_core(text, pos, cache, error)
    if opening is None:
        return None
    children = [opening]
    pos = opening.end
    while True:
        spaces = grammar["spaces"].match_core(text, pos, cache, error)
        if spaces:
            children.append(spaces)
            pos = spaces.end
        word = grammar["zoi_word"].match_core(text, pos, cache, error)
        if word is None:
            return None
        if word.text == opening.text:
            closing = grammar["zoi_close"].match_core(text, pos, cache, error)
            if closing is None:
                return None
            children.append(closing)
            return closing.end, children
        children.append(word)
        pos = word.end


def _match_text(text, pos, cache, error, grammar):
    """Match nested syntax without raising the process-wide recursion limit.

    Parsimonious memoizes every expression at each input offset. If a deeply
    nested clause exhausts the Python stack, retain completed matches, finish
    a pending rule further into the input on a fresh stack, then retry its
    parent. This is safe because even the ZOI matcher is free of side effects.
    """
    pending = [(grammar["text"], pos)]
    while pending:
        rule, start = pending[-1]
        try:
            result = rule.match_core(text, start, cache, error)
        except RecursionError:
            rules = {id(expr): expr for expr in grammar.values()}
            resume = None
            furthest = start
            for key, entries in cache.items():
                for offset, state in list(entries.items()):
                    if state is IN_PROGRESS:
                        del entries[offset]
                        if key in rules and offset > furthest:
                            resume, furthest = rules[key], offset
            if resume is None:
                raise
            pending.append((resume, furthest))
        else:
            pending.pop()
    return result


@lru_cache(maxsize=1)
def _grammar():
    source = Path(__file__).with_name("camxes.peg").read_text(encoding="utf-8")
    # Keep lookup of individual particles and textbook exercises such as
    # "cu melbi" separate from the reference grammar's text production.
    source += """
        lesson = initial_spaces? ((CU_clause bridi_tail) / (lojban_word spaces?))
    """
    grammar = Grammar(source, zoi_body=_zoi_body, parse_text=_match_text)
    grammar.default_rule = grammar["parse_text"]
    return grammar


class Gentufa:
    """Parse a text, retaining its syntax, morphology and original offsets."""

    def __init__(self):
        self.grammar = _grammar()

    def get_parsed_text(self, text, *, strict=False):
        """Use strict=True to accept only Camxes texts (including its fragments)."""
        try:
            return self.grammar.parse(text)
        except ParseError:
            if not strict:
                try:
                    return self.grammar["lesson"].parse(text)
                except ParseError:
                    pass
            raise


def _print_tree(tree):
    """Show structure and words without printing every phoneme or PEG helper."""
    stack = [(tree, 0)]
    while stack:
        node, depth = stack.pop()
        name = node.expr_name
        if node.start == node.end:
            continue
        if is_word(name) or name == "zoi_body":
            print("  " * depth + f"{name} {node.text!r}")
            continue
        if (
            name
            and name[0].islower()
            and not re.search(r"(_\d+|spaces|space_char)$", name)
        ):
            print("  " * depth + name)
            depth += 1
        stack.extend((child, depth) for child in reversed(node.children))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("text")
    cli.add_argument("--strict", action="store_true", help="Disable lesson fragments")
    args = cli.parse_args()
    try:
        _print_tree(Gentufa().get_parsed_text(args.text, strict=args.strict))
    except ParseError as exc:
        sys.exit(f"Error: {exc}")
