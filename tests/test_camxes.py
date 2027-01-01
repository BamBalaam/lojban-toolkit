"""Exercise each selma'o in context and compare word classes with jbovlaste."""

import json
import re
import sys
from pathlib import Path
from xml.etree import ElementTree

import pytest
from parsimonious.exceptions import ParseError

from grammar_parser import Gentufa
from visitor import GentufaVisitor


@pytest.fixture(scope="module")
def parser():
    return Gentufa()


def nodes(root):
    stack = [root]
    while stack:
        node = stack.pop()
        yield node
        stack.extend(reversed(node.children))


EXAMPLES = [
    ("GOI GEhU KOhA CU", "mi goi ko'a ge'u cu klama"),
    ("NOI ZIhE KUhO", "lo gerku poi mi nelci ke'a ku'o zi'e noi xekri ku'o cu sipna"),
    ("A VUhO", "mi .e do vu'o noi prenu ku'o cu tavla"),
    ("FIhO FEhU", "mi fi'o pilno fe'u lo skami cu ciska"),
    ("BAI LA", "mi bau la .lojban. cu tavla do"),
    ("JAI", "mi jai klama"),
    ("CAhA", "mi ca'a klama"),
    ("CUhE", "do cu'e klama"),
    ("KI PU ZI", "mi pu zi ki klama"),
    ("MOhI FAhA", "mi mo'i zu'a klama"),
    ("ROI TAhE", "mi re roi ta'e klama"),
    ("VA VEhA VIhA FEhE", "mi vi ve'a vi'a fe'e re roi klama"),
    ("ZAhO ZEhA", "mi pu ze'a ca'o klama"),
    ("LE NU KEI KU", "lo nu mi klama kei ku cu pluka do"),
    ("GA GI", "ga mi gi do cu klama"),
    ("BIhI GAhO", "mi ga'o bi'i ke'i do cu klama"),
    ("CEhE PEhE JA NUhI NUhU", "nu'i mi ce'e do pe'e je ti ce'e ta nu'u cu prami"),
    ("GIhA VAU", "mi klama gi'e tavla do vau"),
    ("JOI", "mi joi do cu klama"),
    ("GUhA", "mi gu'e sutra gi melbi"),
    ("NA NAI", "mi na klama .i mi .e nai do cu stali"),
    ("NAhE", "mi na'e gleki"),
    ("ZOhU", "ro da zo'u da prenu"),
    ("BU", "gerku bu cu lerfu"),
    ("LAU BY", "lau by. cu lerfu"),
    ("TEI FOI", "tei by. cy. foi cu lerfu"),
    ("UI CAI", ".ui cai mi klama"),
    ("COI DOI DOhU", "coi doi .alis. do'u mi klama"),
    ("LI PA BIhE VUhU LOhO GOhA", "li pa su'i re bi'e pi'i ci lo'o du li ze"),
    ("FUhA BOI", "li fu'a pa boi re boi su'i du li ci"),
    ("JOhI TEhU", "li jo'i pa boi re te'u du li ci"),
    ("PEhO KUhE", "li pe'o su'i pa boi re ku'e du li ci"),
    ("MAI", "pa mai mi klama"),
    ("MAhO", "li pa ma'o by. te'u re du li ci"),
    ("MOhE", "li mo'e lo plise te'u du li pa"),
    ("NIhE", "li ni'e melbi te'u du li pa"),
    ("NAhU", "li pa na'u sumji te'u re du li ci"),
    ("NUhA", "li ci nu'a su'i li pa li re"),
    ("VEI VEhO", "li vei pa su'i re ve'o pi'i ci du li so"),
    ("XI", "ko'a xi re cu klama"),
    ("ZOI", "mi cusku zoi gy. Hello world! .gy."),
    ("FAhO", "mi klama fa'o ignored"),
    ("FUhE FUhO", "fu'e .ui mi klama fu'o"),
    ("LOhU LEhU", "mi cusku lo'u cu klama le'u"),
    ("LU LIhU", "mi cusku lu do klama li'u"),
    ("I NIhO", "mi klama .i do stali ni'o mi tavla"),
    ("SA", "mi sa do klama"),
    ("SEI SEhU", "mi sei do gleki se'u klama"),
    ("SI", "mi si do klama"),
    ("SU", "mi klama su do stali"),
    ("TO TOI", "mi to do stali toi klama"),
    ("TUhE TUhU", "tu'e mi klama .i do stali tu'u"),
    ("Y", "mi y klama"),
    ("ZO", "mi cusku zo klama"),
    ("BAhE SE", "ba'e do se prami mi"),
    ("BE BEI BEhO", "lo tavla be mi bei do be'o cu gleki"),
    ("BO CO", "mi sutra bo tavla co melbi"),
    ("CEI", "mi klama cei broda"),
    ("DAhO", "da'o mi klama"),
    ("FA", "fa mi cu klama fe lo zarci"),
    ("KE KEhE", "mi ke sutra tavla ke'e"),
    ("LAhE LUhU", "la'e di'u lu'u cu jetnu"),
    ("ME MEhU", "mi me do me'u"),
    ("MOI", "mi re moi"),
    ("RAhO", "do go'i ra'o"),
    ("SOI", "mi prami do soi vo'a"),
    ("ZEI", "xy. zei kantu"),
]


@pytest.mark.parametrize("classes,text", EXAMPLES)
def test_selmaho_in_context(parser, classes, text):
    tree = parser.get_parsed_text(text, strict=True)
    assert set(classes.split()) <= {node.expr_name for node in nodes(tree) if node.text}
    output = json.loads(GentufaVisitor(tree).get_json_output())
    assert output["text"] == text
    assert output["sentences"]


def test_dictionary_classifications_and_example_coverage(parser):
    dictionary = Path(__file__).resolve().parents[1] / "dictionary" / "jbovlaste-en.xml"
    covered = {name for classes, _ in EXAMPLES for name in classes.split()}
    classes = set()
    # A single particle need not be an utterance. Test the morphology rule
    # independently from the syntax examples above.
    for _, element in ElementTree.iterparse(dictionary):
        if element.tag != "valsi":
            continue
        if element.get("type") == "cmavo":
            word = element.get("word")
            category = re.match("[A-Zh]+", element.findtext("selmaho")).group()
            classes.add(category)
            tree = parser.grammar["morphology"].parse(word)
            assert category in {node.expr_name for node in nodes(tree)}, word
            output = GentufaVisitor(tree).get_output()
            [segment] = output["sentences"][0]["segments"]
            assert segment[word]["type"].split()[3] == category, word
            assert segment[word]["definition"], word
        element.clear()
    assert classes == covered


@pytest.mark.parametrize(
    "text,rule,part",
    [
        (
            "lo gerku poi mi nelci ke'a ku'o cu sipna",
            "relative_clause",
            "poi mi nelci ke'a ku'o",
        ),
        ("mi djica lo nu do klama kei ku", "subsentence", "do klama"),
        ("mi pu zi ki klama", "tag", "pu zi ki"),
        ("ro da zo'u da prenu", "prenex", "ro da zo'u"),
        ("li pa su'i re bi'e pi'i ci lo'o du li ze", "mex", "pa su'i re bi'e pi'i ci"),
        ("mi sa do klama", "term_sa", "mi sa"),
        ("mi si do klama", "si_clause", "mi si"),
        ("mi klama su do stali", "su_clause", "mi klama su"),
    ],
)
def test_syntax_spans(parser, text, rule, part):
    tree = parser.get_parsed_text(text, strict=True)
    assert part in [n.text.strip() for n in nodes(tree) if n.expr_name == rule]


@pytest.mark.parametrize(
    "text",
    [
        "mi cu cu klama",
        "mi klama ku'o",
        "mi .e cu klama",
        "ge mi prami do",
        "li pa su'i",
        "lo nu mi klama kei kei",
        "mi tavla do .i le",
        "zo",
        "lo'u mi klama",
        "zoi gy. hello .by.",
        "zoi gy. gybroda",
    ],
)
def test_reject_malformed_text(parser, text):
    with pytest.raises(ParseError):
        parser.get_parsed_text(text, strict=True)


def test_lesson_fallback_is_separate_from_syntax(parser):
    for text in ("cu melbi", "ba'e"):
        assert parser.get_parsed_text(text).expr_name == "lesson"
        with pytest.raises(ParseError):
            parser.get_parsed_text(text, strict=True)
    with pytest.raises(ParseError):
        parser.get_parsed_text("mi cu cu klama")


def test_terminator_can_be_elided(parser):
    for suffix in ("", " ku"):
        tree = parser.get_parsed_text("mi klama lo zarci" + suffix, strict=True)
        [ku] = [n for n in nodes(tree) if n.expr_name == "KU_elidible"]
        assert ku.text == suffix.strip()


def test_nested_quotations_keep_interpreter_settings(parser):
    limit = sys.getrecursionlimit()
    depth = 30
    text = "mi cusku lu " * depth + "mi klama" + " li'u" * depth
    tree = parser.get_parsed_text(text, strict=True)
    assert sum(n.expr_name == "text" for n in nodes(tree)) == depth + 1
    assert sys.getrecursionlimit() == limit
    [sentence] = json.loads(GentufaVisitor(tree).get_json_output())["sentences"]
    assert len(sentence["segments"]) == depth * 4 + 2
