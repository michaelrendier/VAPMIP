"""Tuning the Engine, Phase 48: Listing 1 on the page is the real module, runs cold, and prints what the page's session says it prints."""
import ast
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGE = ROOT / "docs/wiki/Tuning-the-Engine/48_sense_and_semantic_disambiguation_the_path_so_far.md"
MODULE = ROOT / "Currentwork/Wernicke/taxonomy_field/equal_split.py"


def module_without_docstring():
    tree = ast.parse(MODULE.read_text())
    tree.body = [n for n in tree.body if not (isinstance(n, ast.Expr) and isinstance(getattr(n, "value", None), ast.Constant) and isinstance(n.value.value, str))]
    lines = MODULE.read_text().splitlines()
    first = tree.body[0].lineno - 1
    return "\n".join(lines[first:]).rstrip() + "\n"


def page_listing():
    m = re.search(r"### Listing 1.*?```python\n(.*?)```", PAGE.read_text(), re.S)
    assert m, "Listing 1 not found on the page"
    return m.group(1)


def test_listing_is_the_module_verbatim():
    assert page_listing().rstrip() == module_without_docstring().rstrip()


def test_listing_runs_cold_and_prints_what_the_page_says():
    ns = {}
    exec(compile(page_listing(), "listing1", "exec"), ns)              # an empty namespace: the listing carries its own imports
    wn = ns["wn"]
    direct, cum = ns["equal_split"](["field"] * 12)
    assert len(wn.synsets("field", "n")) == 17
    tract = wn.synset("tract.n.01")
    assert round(cum[tract], 3) == 2.118
    top = sorted(tract.hyponyms(), key=lambda s: -cum[s])[:3]
    assert {c.name() for c in top} == {"playing_field.n.02", "battlefield.n.01", "field.n.01"}
    assert all(abs(cum[c] - 12 / 17) < 1e-9 for c in top)             # the sense meant gets exactly what the other two get
