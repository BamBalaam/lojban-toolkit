"""Optional differential test using camxes-py's camxes_ilmen_js.json."""

import argparse
import json
from multiprocessing import Pool
from pathlib import Path

from parsimonious.exceptions import ParseError

from grammar_parser import Gentufa
from visitor import GentufaVisitor

# Compare the order and nesting of syntactic constituents shared by the raw PEG
# tree and Camxes' transformed JSON. Whitespace and elisions are encoded differently.
RULES = {
    "sentence",
    "subsentence",
    "relative_clause",
    "prenex",
    "tag",
    "time",
    "space",
    "tense_modal",
    "terms",
    "term",
    "sumti",
    "selbri",
    "bridi_tail",
    "quantifier",
    "number",
    "mex",
    "operand",
    "operator",
    "mex_operator",
    "paragraph",
    "statement",
    "linkargs",
    "links",
    "indicator",
    "vocative",
    "termset",
}


def structure(root):
    stack = [(root, 0)]
    while stack:
        node, depth = stack.pop()
        if isinstance(node, list):
            name = node[0] if node and isinstance(node[0], str) else None
            children = [part for part in node if isinstance(part, list)]
        else:
            if node.start == node.end:
                continue
            name, children = node.expr_name, node.children
        if name in RULES:
            yield depth, name
            depth += 1
        stack.extend((child, depth) for child in reversed(children))


def check(case):
    index, example = case
    text, expected = example["txt"], example["out"]
    try:
        tree = Gentufa().get_parsed_text(text, strict=True)
    except ParseError as exc:
        if expected != "ERROR":
            raise AssertionError(f"Unexpected rejection at #{index} {text!r}") from exc
        return False
    if expected == "ERROR":
        raise AssertionError(f"Unexpected acceptance at #{index} {text!r}")
    if list(structure(tree)) != list(structure(json.loads(expected))):
        raise AssertionError(f"Different syntax at #{index} {text!r}")
    if json.loads(GentufaVisitor(tree).get_json_output())["text"] != text:
        raise AssertionError(f"Lost input at #{index} {text!r}")
    return True


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("corpus", type=Path)
    cli.add_argument("--jobs", type=int, default=1)
    args = cli.parse_args()
    examples = json.loads(args.corpus.read_text(encoding="utf-8"))["specs"]
    with Pool(args.jobs) as pool:
        accepted = sum(pool.imap_unordered(check, enumerate(examples), chunksize=8))
    print(
        f"{len(examples)} cases matched, {accepted} accepted, {len(examples) - accepted} rejected"
    )
