# Gentufa

Gentufa parses Lojban text with the Camxes grammar. It returns a Parsimonious
tree with the original spelling and offsets. The grammar includes morphology,
sentence and paragraph structure, relative clauses, abstractions, tense and
space, logical connectives, mathematical expressions, quotations and corrections.

## Usage

```python
from grammar_parser import Gentufa
from visitor import GentufaVisitor

parser = Gentufa()
tree = parser.get_parsed_text("mi djica lo nu do klama kei ku", strict=True)
assert tree.expr_name == "text"
print(GentufaVisitor(tree).get_json_output())
```

Run `python3 grammar_parser/gentufa.py --strict "mi klama lo zarci"` to see a
compact syntax tree. The Python result also contains the low-level PEG rules.

- With `strict=True`, a parse must consume the entire input under the Camxes
  `text` rule. This includes grammatical fragments, elidable terminators and
  the rule for ignoring text after `fa'o`. Invalid input raises
  `parsimonious.exceptions.ParseError`.
- The default also supports looking up a single word and practicing a predicate
  after `cu`, such as the textbook exercise `cu melbi`. These extra parses have
  a `lesson` root. A successful parse establishes syntax only. It does not
  check meaning or whether a speaker supplied the expected arguments.
- Use `parser.grammar["morphology"].parse(text)` to examine word boundaries
  independently of sentence syntax. For word definitions and top-level
  sentences, see the [visitor](../visitor/README.md).

The root and internal rule names now follow Camxes. Code reading the original
flat `LOJBAN_TEXT` tree should use the visitor for its list of segments. The
parser no longer appends an artificial `EOL` word. The earlier `gerna.peg`
still supplies short teaching glosses for the words it covers.

## Reference and validation

[camxes.peg](camxes.peg) comes from
[camxes-py at b55d7a5](https://github.com/lojban/camxes-py/blob/b55d7a54b70c0c7e8d02eb6f74a09c0a7b4b3172/camxes_py/parsers/camxes_ilmen.peg),
the Parsimonious port of [Ilmentufa's Camxes](https://github.com/lojban/ilmentufa/tree/778ea138f7d150121ca722db7536ce3b123943ac).
See [the MIT notices](LICENSE.camxes.txt). This version uses the standard
grammar in that snapshot. Experimental dialects can differ.

The local PEG delegates ZOI delimiter matching to a Python rule, handles
newlines in the end-of-input and FAhO rules, and trims trailing whitespace.
The delimiter is local to each match. Deeply nested clauses reuse completed
matches on a fresh stack without changing Python's global recursion limit.
The grammar and dictionary ship with the toolkit. Parsing is offline.

`make tests` includes [examples of all 122 selma'o](../tests/test_camxes.py)
and checks the word classes of all 598 cmavo in the bundled English dictionary.
For a larger comparison, download the
[Camxes JavaScript reference cases](https://github.com/lojban/camxes-py/blob/b55d7a54b70c0c7e8d02eb6f74a09c0a7b4b3172/test/camxes_ilmen_js.json)
and run the following command from the repository root.

```sh
python3 -m tests.check_camxes_corpus /path/to/camxes_ilmen_js.json --jobs 4
```

This checks acceptance and rejection, the order and nesting of 26 shared
syntax rules, and JSON serialization for accepted inputs. The two parsers
represent whitespace, elisions and some lexical details differently.

## Coverage by section of The Complete Lojban Language

The original 88 entries below are all covered by the context tests. The
section numbers are retained as a study guide.

- selma'o GEhU (Section 8.3)
- selma'o GOI (Section 8.3)
- selma'o KUhO (Section 8.1)
- selma'o NOI (Section 8.1)
- selma'o VUhO (Section 8.8)
- selma'o ZIhE (Section 8.4)
- selma'o FEhU (Section 9.5)
- selma'o FIhO (Section 9.5)
- selma'o BAI (Section 9.6)
- selma'o JAI (Section 9.12)
- selma'o CAhA (Section 10.19)
- selma'o CUhE (Section 10.24)
- selma'o FEhE (Section 10.11)
- selma'o KI (Section 10.13)
- selma'o MOhI (Section 10.8)
- selma'o ROI (Section 10.9)
- selma'o TAhE (Section 10.9)
- selma'o VEhA (Section 10.5)
- selma'o VIhA (Section 10.7)
- selma'o ZAhO (Section 10.10)
- selma'o ZEhA (Section 10.5)
- selma'o NU (Section 11.1 and Section 5.9)
- selma'o KEI (Section 11.1 and Section 5.9)
- selma'o A (Section 14.6)
- selma'o BIhI (Section 14.16)
- selma'o CEhE (Section 14.11 and Section 16.7)
- selma'o GA (Section 14.5)
- selma'o GAhO (Section 14.16)
- selma'o GIhA (Section 14.3)
- selma'o JA (Section 14.3 and Section 5.6)
- selma'o JOI (Section 14.14 and Section 5.6)
- selma'o GUhA (Section 14.3 and Section 5.6)
- selma'o GI (Section 14.5 and Section 5.6)
- selma'o NA (Section 14.3 and Section 15.7)
- selma'o NAI (Section 14.3 and Section 15.7)
- selma'o NUhI (Section 14.11 and Section 16.7)
- selma'o NUhU (Section 14.11)
- selma'o PEhE (Section 14.11)
- selma'o VAU (Section 14.9)
- selma'o NAhE (Section 15.4)
- selma'o ZOhU (Section 16.2 and Section 19.4)
- selma'o BU (Section 17.4)
- selma'o FOI (Section 17.6)
- selma'o LAU (Section 17.14)
- selma'o TEI (Section 17.6)
- selma'o CAI (Section 13.4)
- selma'o DOI (Section 13.14)
- selma'o DOhU (Section 13.14)
- selma'o BIhE (Section 18.5)
- selma'o BOI (Section 18.6)
- selma'o FUhA (Section 18.16)
- selma'o JOhI (Section 18.15)
- selma'o KUhE (Section 18.6)
- selma'o LI (Section 18.5)
- selma'o LOhO (Section 18.17)
- selma'o MAI (Section 18.19 and Section 19.1)
- selma'o MAhO (Section 18.6)
- selma'o MOhE (Section 18.18)
- selma'o NAhU (Section 18.18)
- selma'o NIhE (Section 18.18)
- selma'o NUhA (Section 18.19 and Section 5.9)
- selma'o PA (Section 18.2)
- selma'o PEhO (Section 18.6)
- selma'o TEhU (Section 18.15)
- selma'o VEI (Section 18.5)
- selma'o VEhO (Section 19.5)
- selma'o VUhU (Section 18.5)
- selma'o XI (Section 18.13)
- selma'o ZOI (Section 19.10)
- selma'o FAhO (Section 19.15)
- selma'o FUhE (Section 19.8)
- selma'o FUhO (Section 19.8)
- selma'o LEhU (Section 19.9)
- selma'o LIhU (Section 19.9)
- selma'o LOhU (Section 19.9)
- selma'o LU (Section 19.9)
- selma'o NIhO (Section 19.3)
- selma'o SA (Section 19.13)
- selma'o SEI (Section 19.12)
- selma'o SEhU (Section 19.12)
- selma'o SI (Section 19.13)
- selma'o SU (Section 19.13)
- selma'o TO (Section 19.12)
- selma'o TOI (Section 19.12)
- selma'o TUhE (Section 19.2)
- selma'o TUhU (Section 19.2)
- selma'o Y (Section 19.14)
- selma'o ZO (Section 19.10)
