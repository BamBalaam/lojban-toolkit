from grammar_parser import glosses


def _cmavo(literal, category):
    return {
        literal: {
            "definition": glosses.CMAVO[literal],
            "type": "cmavo / selma'o " + category,
        }
    }


def visit_BO(self, node, visited_children):
    return _cmavo(node.text.strip(), "BO")


def visit_SELMAhO_SE(self, node, visited_children):
    return _cmavo(node.text.strip(), "SE / varying order of sumti")


def visit_SELMAhO_LE(self, node, visited_children):
    return _cmavo(node.text.strip(), "LE / description")


def visit_KU(self, node, visited_children):
    return _cmavo(node.text.strip(), "KU")


def visit_SELMAhO_LAhE(self, node, visited_children):
    return _cmavo(node.text.strip(), "LAhE / sumti qualifier")


def visit_LUhU(self, node, visited_children):
    return _cmavo(node.text.strip(), "LUhU")


def visit_SELMAhO_COI(self, node, visited_children):
    return _cmavo(node.text.strip().rstrip("."), "COI / vocative words")


def visit_LA(self, node, visited_children):
    return _cmavo(node.text.strip(), "LA / named entity")


def visit_SELMAhO_KOhA(self, node, visited_children):
    return visited_children[0]


def visit_KOhA_MI_SERIES(self, node, visited_children):
    return _cmavo(node.text.strip(), "KOhA (mi series) / personal pronouns")


def visit_KOhA_TI_SERIES(self, node, visited_children):
    return _cmavo(node.text.strip(), "KOhA (ti series) / demonstrative pronouns")


def visit_KOhA_DIhU_SERIES(self, node, visited_children):
    return _cmavo(node.text.strip(), "KOhA (di'u series) / utterance pronouns")


def visit_KOhA_RI_SERIES(self, node, visited_children):
    return _cmavo(node.text.strip(), "KOhA (ri series) / anaphoric pronouns")


def visit_KOhA_ZOhE_SERIES(self, node, visited_children):
    return _cmavo(node.text.strip(), "KOhA (zo'e series) / indefinite pronouns")


def visit_KOhA_OTHER(self, node, visited_children):
    return visited_children[0]


def visit_MA(self, node, visited_children):
    return _cmavo(node.text.strip(), "KOhA")


def visit_SELMAhO_GOhA(self, node, visited_children):
    return visited_children[0]


def visit_GOhA_GOhI_SERIES(self, node, visited_children):
    return _cmavo(node.text.strip(), "GOhA (go'i series) / anaphoric pronouns")


def visit_GOhA_OTHER(self, node, visited_children):
    return visited_children[0]


def visit_MO(self, node, visited_children):
    return _cmavo(node.text.strip(), "GOhA")


def visit_CU(self, node, visited_children):
    return _cmavo(node.text.strip(), "CU")


def visit_SELMAhO_VA(self, node, visited_children):
    return _cmavo(node.text.strip(), "VA / spacial tense")


def visit_SELMAhO_FAhA(self, node, visited_children):
    return _cmavo(node.text.strip(), "FAhA / spacial tense")


def visit_SELMAhO_PU(self, node, visited_children):
    return _cmavo(node.text.strip(), "PU / temporal tense")


def visit_SELMAhO_ZI(self, node, visited_children):
    return _cmavo(node.text.strip(), "ZI / temporal tense")


def visit_SELMAhO_UI(self, node, visited_children):
    return _cmavo(node.text.strip(), "UI / discursive+evidentials")


def visit_KE(self, node, visited_children):
    return _cmavo(node.text.strip(), "KE")


def visit_KEhE(self, node, visited_children):
    return _cmavo(node.text.strip(), "KehE")


def visit_SELMAhO_BE(self, node, visited_children):
    return _cmavo(node.text.strip(), "BE")


def visit_SELMAhO_BEI(self, node, visited_children):
    return _cmavo(node.text.strip(), "BEI")


def visit_SELMAhO_BEhO(self, node, visited_children):
    return _cmavo(node.text.strip(), "BEhO")


def visit_SELMAhO_CO(self, node, visited_children):
    return _cmavo(node.text.strip(), "CO")


def visit_SELMAhO_FA(self, node, visited_children):
    return _cmavo(node.text.strip(), "FA / tagging sumti explicitly")

def visit_SELMAhO_ZEI(self, node, visited_children):
    return {
        "zei": {
            "definition": glosses.CMAVO["zei"],
            "type": "cmavo / selma'o ZEI",
            "compound": node.text.strip(),
        }
    }

def visit_KOhA_ASSIGNED_SERIES(self, node, visited_children):
    return _cmavo(node.text.strip(), "KOhA (ko'a series) / assigned pro-sumti")


def visit_KOhA_VOhA_SERIES(self, node, visited_children):
    return _cmavo(node.text.strip(), "KOhA (vo'a series) / reflexive pronouns")


def visit_MIhE(self, node, visited_children):
    return _cmavo(node.text.strip(), "MIhE")


def visit_LU(self, node, visited_children):
    return _cmavo(node.text.strip(), "LU")


def visit_LIhU(self, node, visited_children):
    return _cmavo(node.text.strip(), "LIhU")


def visit_SELMAhO_PA(self, node, visited_children):
    return _cmavo(node.text.strip(), "PA / number/quantifier")


def visit_SELMAhO_GUhA(self, node, visited_children):
    return _cmavo(node.text.strip(), "GUhA / forethought logical connective")
