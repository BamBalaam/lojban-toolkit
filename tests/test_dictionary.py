from copy import deepcopy

from dictionary import Jbovlaste


def test_word_results_do_not_share_glosses():
    dictionary = Jbovlaste()
    entry = dictionary.get_word_struct("klama")
    original = deepcopy(entry)
    entry["glosswords"][0]["word"] = "changed"
    entry["glosswords"].clear()
    assert dictionary.get_word_struct("klama") == original
    assert Jbovlaste().get_word_struct("klama") == original


def test_whole_dict_is_an_independent_snapshot():
    dictionary = Jbovlaste()
    snapshot = dictionary.get_whole_dict()
    original = deepcopy(dictionary.get_word_struct("klama"))
    snapshot["gismu"]["klama"]["glosswords"].clear()
    del snapshot["gismu"]["klama"]
    assert Jbovlaste().get_word_struct("klama") == original


def test_repeated_place_in_dictionary_definition():
    entry = Jbovlaste().get_definition_arguments("citri")
    assert entry["args"] == ["$x_{1}$", "$x_{2}$", "$x_{3}$"]
    assert entry["max_args"] == 3


def test_keep_distinct_places_in_first_occurrence_order():
    definition = "$b_{2}$ of $a_{1}$ or $b_{2}$ with $c_{1}$"
    result = Jbovlaste().decompose_definition(definition)
    assert result == {
        "args": ["$b_{2}$", "$a_{1}$", "$c_{1}$"],
        "max_args": 3,
        "definition": definition,
    }
