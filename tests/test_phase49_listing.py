"""Tuning the Engine, Phase 49: Listing 1 on the page is the real module, runs cold, and prints what the page's session says it prints."""
import ast
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGE = ROOT / "docs/wiki/Tuning-the-Engine/49_semantic_orbweaver_basins_a_usage_field_on_the_hierarchy.md"
MODULE = ROOT / "Currentwork/Wernicke/taxonomy_field/node_prior.py"


def module_without_docstring():
    text = MODULE.read_text()
    tree = ast.parse(text)
    first = next(n for n in tree.body if not (isinstance(n, ast.Expr) and isinstance(getattr(n, "value", None), ast.Constant) and isinstance(n.value.value, str)))
    return "\n".join(text.splitlines()[first.lineno - 1:]).rstrip() + "\n"


def page_listing():
    m = re.search(r"### Listing 1.*?```python\n(.*?)```", PAGE.read_text(), re.S)
    assert m, "Listing 1 not found on the page"
    return m.group(1)


def test_listing_is_the_module_verbatim():
    assert page_listing().rstrip() == module_without_docstring().rstrip()


def test_listing_runs_cold_and_prints_what_the_page_says():
    ns = {}
    exec(compile(page_listing(), "listing1", "exec"), ns)
    wn = ns["wn"]
    memo = {}
    p = wn.synset("tract.n.01")
    outcomes, pi = ns["subtree_prior"](p, memo)
    assert len(outcomes) == 40 and round(1 / len(outcomes), 4) == 0.025 and abs(sum(pi) - 1) < 1e-12
    top = sorted(zip(outcomes, pi), key=lambda t: -t[1])[:4]
    assert [(o.name(), round(x, 4)) for o, x in top] == [("park.n.01", 0.2099), ("desert.n.01", 0.1440), ("plot.n.02", 0.1358), ("site.n.01", 0.1111)]
    fr = ns["fisher_rao"]
    assert (round(fr([1, 0, 0], [0, 1, 0]), 4), round(fr([1, 1], [1, 1]), 4), round(fr([3, 1], [1, 3]), 4)) == (3.1416, 0.0, 1.0472)
