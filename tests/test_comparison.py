from echospace.comparisons import best_spaces, comparison_table


def item(name, s):
    return {"name": name, "features": {}, "scores": {"Study": {"score": s}}}


def test_ranking_ties_and_missing():
    items = [item("silent", None), item("a", 50), item("b", 90), item("c", 90)]
    assert best_spaces(items, "Study") == ["b", "c"]
    assert comparison_table(items, "Study")["Location"].iloc[-1] == "silent"
    assert best_spaces([], "Study") == [] and comparison_table([], "Study").empty
