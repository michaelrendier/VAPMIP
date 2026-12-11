import sys, hashlib, pathlib, pytest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import harness as H

def test_vendor_pristine():
    assert H.verify_pristine() == 9

def test_vendor_matches_installed_release():
    import html2text, os
    a = pathlib.Path(html2text.__file__).parent; b = H.VENDOR / "html2text"
    for p in b.glob("*.py"):
        assert hashlib.sha256(p.read_bytes()).hexdigest() == hashlib.sha256((a / p.name).read_bytes()).hexdigest(), p.name

def test_tamper_is_refused(tmp_path, monkeypatch):
    v = tmp_path / "v"; (v / "html2text").mkdir(parents=True)
    (v / "html2text" / "x.py").write_text("changed")
    (v / "MANIFEST.sha256").write_text("0" * 64 + "  html2text/x.py\n")
    monkeypatch.setattr(H, "VENDOR", v); monkeypatch.setattr(H, "MANIFEST", v / "MANIFEST.sha256")
    with pytest.raises(H.TamperError):
        H.verify_pristine()

def test_sep_region_and_plain_text():
    page = '<html><body><div id="navigation"><a href="x">Menu</a></div><div id="preamble"><p>Abduction is <em>explanatory</em> reasoning.</p></div><div id="main-text"><h2>1. Peirce</h2><ul><li>A first <a href="u">point</a>.</li></ul></div><div id="bibliography"><p>Smith 1999.</p></div></body></html>'
    text, rep = H.Harness().convert(page)
    assert rep["region"] == "preamble+main-text"
    assert "Menu" not in text and "Smith" not in text
    assert "Abduction is explanatory reasoning." in text and "A first point." in text and "](" not in text

def test_fallback_whole_document():
    text, rep = H.Harness().convert(b"<p>Just a paragraph here.</p>")
    assert rep["region"] == "whole-document" and "Just a paragraph here." in text

def test_misses_reported_not_hidden():
    _, m = H.feed_out("see https://x.org and [1] and �\n")
    assert m["url"] == 1 and m["footnote_marker"] == 1 and m["replacement_char"] == 1
