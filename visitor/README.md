# GentufaVisitor

`get_output()` returns the input `text` and a list of `sentences`. Each sentence
has its source text and a list of `segments`. A word maps its spelling to a
type and definition. Adjacent predicates in the same tanru form a list.
Predicates can also include dictionary glosses and argument places.

The visitor follows the parse tree when splitting sentences. In
`mi cusku lu do klama .i mi stali li'u .i mi tavla` the quoted link stays
inside the first sentence. Delimited ZOI content is one quotation segment.
The visitor keeps correction words and the words they erase for study.
A predicate can have valid morphology even when the bundled dictionary has
no definition. Its segment retains its grammatical type and reports the
missing definition explicitly.

Use the [parser's syntax tree](../grammar_parser/README.md) for nested clauses,
exact word boundaries and elided terminators.

## Usage

Module can either be imported and used in other python files

```
from grammar_parser import Gentufa
from visitor import GentufaVisitor

parse_tree = Gentufa().get_parsed_text("mi klama le zarci")
visitor = GentufaVisitor(parse_tree)
visitor.get_json_output()
```

or run as-is

`python3 visitor/gentufa_visitor.py "mi klama le zarci"`