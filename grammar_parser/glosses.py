"""Read short English definitions from literal cmavo rules in gerna.peg."""

import re
from pathlib import Path
from types import MappingProxyType


def read_glosses(grammar):
    # Match only a named literal with a word boundary and an inline gloss.
    # COI and COhO also accept an optional trailing pause.
    rule = re.compile(r"""^\w+\s*=\s*"([^"]+)"\s+(?:'\.'\{0,1\}\s+)?_\s*#\s*(.+)$""")
    definitions = {}
    for line in grammar.splitlines():
        match = rule.match(line)
        if match:
            word, meaning = match.groups()
            definitions[word] = meaning.strip()
    return definitions


CMAVO = MappingProxyType(
    read_glosses(Path(__file__).with_name("gerna.peg").read_text(encoding="utf-8"))
)
