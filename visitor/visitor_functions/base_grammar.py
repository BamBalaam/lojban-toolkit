def visit_LOJBAN_TEXT(self, node, visited_children):
    first, subsequent, _ = visited_children
    self.output["sentences"].append(first)
    # The visitor returns a node for an empty repetition, otherwise a list.
    if isinstance(subsequent, list):
        self.output["sentences"].extend(subsequent)

def visit_SENTENCE(self, node, visited_children):
    sentence = {"sentence": node.text, "segments": []}
    for child in visited_children:
        sentence["segments"].append(child)
    return sentence

def visit_SUBSEQUENT_SENTENCE(self, node, visited_children):
    return visited_children[1]

def visit_LOJBAN_WORDS_OR_EXPRESSIONS(self, node, visited_children):
    return visited_children[0]

def visit_CMAVO(self, node, visited_children):
    return visited_children[0]

def visit_TANRU_OR_BRIVLA(self, node, visited_children):
    return visited_children[0]

def visit_BRIVLA(self, node, visited_children):
    return visited_children[0]

def visit_TANRU(self, node, visited_children):
    return visited_children

def _visit_brivla(self, node, visited_children):
    literal = visited_children[0][0].text
    struct = self.dictionary.get_word_struct(literal)
    struct["sumti"] = self.dictionary.get_definition_arguments(literal)["args"]
    return {literal: struct}

def visit_GISMU(self, node, visited_children):
    return _visit_brivla(self, node, visited_children)

def visit_LUJVO(self, node, visited_children):
    return _visit_brivla(self, node, visited_children)

def visit_FUhIVLA(self, node, visited_children):
    return _visit_brivla(self, node, visited_children)

def visit_CMENE(self, node, visited_children):
    literal = node.text.strip()
    return {literal: {"type": "cmene", "definition": "name of a person or thing"}}
