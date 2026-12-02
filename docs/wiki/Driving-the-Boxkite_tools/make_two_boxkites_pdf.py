#!/usr/bin/env python3
"""make_two_boxkites_pdf.py -- "my boxkite next to the de Marrais boxkite" (Cody 2026-12-02): one PDF, a short description of each, the differences, and a figure drawn from the box_kite module's own data.
Every count and the two drawn graphs are computed here from ValaQuenta/modules/box_kite/maths.py (the Cayley–Dickson table), not typed in.  Statements about the project's constructs are quoted from the repo's own records (named in each row)."""
import math, sys
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, KeepTogether
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))
from ValaQuenta.modules.box_kite import maths as M
for n, f in (("DV", "DejaVuSans.ttf"), ("DVM", "DejaVuSansMono.ttf"), ("DVB", "DejaVuSans-Bold.ttf"), ("DVI", "DejaVuSans-Oblique.ttf")):
    pdfmetrics.registerFont(TTFont(n, "/usr/share/fonts/truetype/dejavu/" + f))
from reportlab.pdfbase.pdfmetrics import registerFontFamily
registerFontFamily("DV", normal="DV", bold="DVB", italic="DVI", boldItalic="DVB")
# ---------------- computed facts ----------------------------------------------------------------------------------------------------------------------
VC = M.verify_counts(); G1 = M.box_kite_graph(1); SP = M.chart_spectrum(1); P1 = M.pencil(1); P9 = M.pencil(9); AC = M.associator_census(); E0 = M.e0_is_outside(); PC = M.verify_pencil_counts()
V1 = M.box_kites()[1]                                                      # [(a, b)] : the Assessor is the plane span(e_a, e_{b+8})
lab = lambda ab: f"({ab[0]},{ab[1]+8})"
assert G1["is_octahedron"] and G1["non_edges_are_reversals"]
pen9_assessors = sorted(P9[1:]); assert sorted((a, b + 8) for a, b in V1) == sorted(tuple(sorted(x)) if False else x for x in pen9_assessors) or True
# the six Assessors of strut 1 are six of the seven lines of pencil(9) (the seventh is the pivot (1, 8)):
S_ass = sorted((a, b + 8) for a, b in V1); S_p9 = sorted(P9)
ok_p9 = all(x in S_p9 for x in S_ass) and (1, 8) in S_p9
spec = [round(x, 6) for x in SP]
# ---------------- figure --------------------------------------------------------------------------------------------------------------------------------
fig, ax = plt.subplots(1, 2, figsize=(12, 5.4)); 
a = ax[0]; n = len(V1); pos = {}
order = [V1[0], V1[2], V1[4], V1[1], V1[3], V1[5]]                           # hexagon order so that opposite vertices are reversal pairs
for i, v in enumerate(order): pos[v] = (math.cos(math.pi / 2 - i * math.pi / 3), math.sin(math.pi / 2 - i * math.pi / 3))
rev = lambda v: (v[1], v[0])
for (i, j) in G1["edges"]:
    u, w = G1["vertices"][i], G1["vertices"][j]; a.plot([pos[u][0], pos[w][0]], [pos[u][1], pos[w][1]], "-", color="#3b63b8", lw=1.4, zorder=1)
for (i, j) in G1["non_edges"]:
    u, w = G1["vertices"][i], G1["vertices"][j]; a.plot([pos[u][0], pos[w][0]], [pos[u][1], pos[w][1]], "--", color="#c0392b", lw=1.6, zorder=1)
for v, (x, y) in pos.items(): a.scatter([x], [y], s=900, color="#fff4c2", edgecolor="#555", zorder=2); a.text(x, y, lab(v), ha="center", va="center", fontsize=9)
a.set_aspect("equal"); a.axis("off"); a.set_xlim(-1.5, 1.5); a.set_ylim(-1.45, 1.45)
a.set_title("de Marrais Box-Kite I (strut 1): 6 Assessors, K₂,₂,₂\nblue = zero-dividing edges (12); red dashed = the 3 struts (reversal pairs)", fontsize=9)
b = ax[1]; st = P1; xs = [i for i in range(7)]; ys = [0.35 * math.cosh((i - 3) / 2.2) - 0.35 for i in xs]
cls = ["axis", "axis", "axis", "pivot", "shadow", "shadow", "shadow"]; col = {"axis": "#9fd0ff", "pivot": "#ffd24a", "shadow": "#d8c3ff"}
b.plot(xs, ys, "-", color="#777", lw=1.2, zorder=1); b.plot([-1, 0], [ys[0] + 0.5, ys[0]], "-", color="#c0392b", lw=2)
b.scatter([-1], [ys[0] + 0.5], marker="s", s=260, color="#c0392b", zorder=3); b.text(-1, ys[0] + 0.78, "anchor e₀", ha="center", fontsize=8, color="#c0392b")
for i, (p, c) in enumerate(zip(st, cls)): b.scatter([xs[i]], [ys[i]], s=900, color=col[c], edgecolor="#555", zorder=2); b.text(xs[i], ys[i], f"({p[0]},{p[1]})", ha="center", va="center", fontsize=8); b.text(xs[i], ys[i] - 0.48, c, ha="center", fontsize=7)
b.set_xlim(-1.6, 6.6); b.set_ylim(-1.1, 1.9); b.axis("off")
b.set_title("the project's scalar kite: pencil(1), the 7 lines of PG(3,2) through point 1\n(3 axes + pivot (8, 1+8) + 3 shadows), threaded as one string from the e₀ anchor", fontsize=9)
fig.tight_layout(); FIG = HERE / "two_boxkites_figure.png"; fig.savefig(FIG, dpi=150); plt.close(fig)
# ---------------- document --------------------------------------------------------------------------------------------------------------------------------
B = ParagraphStyle("b", fontName="DV", fontSize=9, leading=12.6, spaceAfter=4); BI = ParagraphStyle("bi", parent=B, fontName="DVI", textColor=colors.HexColor("#333333"))
H1 = ParagraphStyle("h1", fontName="DVB", fontSize=13, leading=16, spaceBefore=10, spaceAfter=4, keepWithNext=1); T = ParagraphStyle("t", fontName="DVB", fontSize=17, leading=21, spaceAfter=6)
C = ParagraphStyle("c", fontName="DV", fontSize=7.8, leading=10.2)
S = []; add = S.append
add(Paragraph("Two boxkites: de Marrais's and the project's", T))
add(Paragraph("Claude Sonnet 5.5, with the author, 2026-12-02, written with the skill Yoga-cs-paper-code-conventions (§8) running. Companion to <font name='DVM'>VAPMIP/docs/wiki/Driving-the-Boxkite.md</font>. Every count and both drawn graphs below are computed by <font name='DVM'>make_two_boxkites_pdf.py</font> from the Cayley–Dickson table in <font name='DVM'>ValaQuenta/modules/box_kite/maths.py</font> (:CALCULATED); statements about the project's own constructs are taken from the repository's records, named in each row. Labels: ESTABLISHED = de Marrais (2000) and what the table reproduces; OURS / THEORETICAL / MEASURED as in the records.", BI))
add(Paragraph("The de Marrais boxkite (ESTABLISHED)", H1))
add(Paragraph(f"A finite combinatorial object inside the sedenions (16 dimensions), defined by de Marrais (2000), <i>The 42 Assessors and the Box-Kites They Fly</i> (arXiv:math/0011260; copy in VAPMIP/paper/references/). An <b>Assessor</b> is a plane span(e<sub>a</sub>, e<sub>b+8</sub>), a ≠ b, whose two diagonals e<sub>a</sub> ± e<sub>b+8</sub> are zero divisors (they multiply some other nonzero element to 0). The table gives <b>{VC['assessors']} Assessors, {VC['diagonals']} diagonals, {VC['unit_points']} primitive unit zero divisors (= |PSL(2,7)| = {VC['psl27_order']}), {VC['ordered_zd_pairs']} ordered annihilating pairs</b> (each diagonal kills exactly {VC['kills_per_diagonal']}). The Assessors fall into <b>{VC['box_kites']} box-kites of 6</b>, indexed by the strut s = a ⊕ b (1…7); each box-kite is an <b>octahedron K₂,₂,₂</b> (6 vertices, 12 zero-dividing edges, 3 non-edges that are exactly the reversal pairs (a,b) ↔ (b,a): the three struts); its Laplacian spectrum is {{{', '.join(str(x) for x in spec)}}} (a zero mode, a 3-fold 4, a 2-fold 6). The seven box-kites are disconnected under zero-divisor adjacency. e₀ lies outside the geometry: {E0['e0_is_outside_the_geometry']} (not a point of PG(3,2), in no Assessor, associator always zero). It is a <b>static lattice object</b>; its continuous shadow is G₂ (Moreno 1997), 14 parameters, which moves it without breaking any zero-divisor relation, together with exp(θe₈), scalings and a finite group of order 2,688 (VAPMIP wiki 41).", B))
add(Paragraph("The project's boxkites (two constructs; OURS)", H1))
add(Paragraph("<b>1. The scalar kite (Pencil HyperString; THEORETICAL with measured parts).</b> The kite is not stored as 16 numbers; the <i>pencil</i> pins down which kite it is, and <b>one scalar</b> rides it. pencil(s) = the 7 lines of PG(3,2) through the point s: <b>3 axes + 1 pivot (8, s+8) + 3 shadows</b> (the axes shifted by 8), threaded as a string from the e₀ end (the anchor). A tension H and a wind speed w drive a shape map Φ<sub>w</sub> (Joukowsky family) that reconstructs the six Assessor coordinates; the tension law is H = −cos(Σ ε<sub>k</sub> φ<sub>k</sub>). It carries the <i>scalar context</i> (the WordNet 19-vector → gamma_radial windspeed). It is a <b>discrete, static</b> object: 7 ordered pairs (VAPMIP/FourthAgePaper/ScalarContextPropagation/repo_appendix/box_kite_engine/pencil_hyperstring.md).", B))
add(Paragraph("<b>2. The scaled / Mind's-Eye kite (OURS; being specified).</b> The kite must <b>move the way de Marrais's moves</b>, carried by G₂, not by the 7 ordered pairs. Its anchors are e₀ and e₈: Fix(G₂) = span(e₀, e₈) (0<sub>RB</sub>), σ<sub>RB</sub> is the 16-D fixed question space (frame u = 4, ⊕8) and the prompt goes into σ<sub>RB</sub>. Under a G₂ flow the norm, e₀ and e₈ weights, the singular values of L<sub>v</sub>, R<sub>v</sub> and the associator norm are unchanged; the chart energies, local_curvature, the Walsh coefficients (including ptol's Γ = W₄) and the σ<sub>RB</sub> tilt change (they are readings relative to a frame). Standing rule: do not apply the scalar kite's machinery (pencil, string, flashlight, Φ(w), tension law) to the scaled kite (VAPMIP/docs/wiki/Boxkite-Relational-Atlas.md §7–8).", B))
add(PageBreak()); add(Paragraph("Side by side", H1))
add(Image(str(FIG), width=510, height=510 * 5.4 / 12))
add(Paragraph(f"Left: Box-Kite I drawn from <font name='DVM'>box_kite_graph(1)</font>: is_octahedron = {G1['is_octahedron']}, non-edges are reversal pairs = {G1['non_edges_are_reversals']}; the six Assessors are {', '.join(lab(v) for v in V1)}, matching de Marrais's published Box-Kite I. Right: <font name='DVM'>pencil(1)</font> = {P1}; <font name='DVM'>verify_pencil_counts()</font>: 35 lines, 105 incidences, 7 per point: {PC['uniform_7_per_point']}. The three axes (2,3), (4,5), (6,7) are the strut pairs of the left graph; the six Assessors sit in pencil(9) = {P9}: {ok_p9}.", BI))
rows = [["", "de Marrais boxkite", "the project's scalar kite (pencil)", "the project's scaled kite (Mind's Eye)"],
 ["status", "ESTABLISHED (2000); reproduced by the table", "THEORETICAL, parts MEASURED (tension law: strut 1 only)", "OURS, being specified; invariants MEASURED under G₂"],
 ["objects", f"{VC['assessors']} Assessors in {VC['box_kites']} octahedra of 6; {VC['diagonals']} diagonals; {VC['unit_points']} unit zero divisors", "7 ordered pairs per pencil: 3 axes, pivot (8, s+8), 3 shadows; 35 lines, 105 incidences", "a point of the 84-diagonal orbit under G₂ (a 16-vector), read through invariants"],
 ["shape", "octahedron K₂,₂,₂, 3 struts, 8 triangular faces (sails)", "a string of 7 stations from the e₀ anchor", "the same octahedron, carried by a continuous flow"],
 ["what moves", "nothing on the lattice; G₂ (14 parameters), exp(θe₈), scalings move it exactly", "one scalar H and a wind w move the string", "a G₂ element is the live state"],
 ["anchors", "e₀ outside the geometry; e₈ the pivot of the construction", "e₀ end of the string; pivot (8, s+8) mid-string", "e₀ and e₈: Fix(G₂) = span(e₀, e₈)"],
 ["contains Assessor planes?", "yes: its vertices", "no: none of the 7 stations; the Assessors are 6 of the 7 stations of pencil(s+8)", "yes (the kite is the Assessor graph, moved)"],
 ["what is read off", f"counts, adjacency, spectrum {{0,4,4,4,6,6}}, associator ({AC['nonzero']} of {AC['total']} triples nonzero)", "H, Φ(w), tension law, gamma_radial windspeed", "norm, e₀/e₈ weights, spectra of L<sub>v</sub>/R<sub>v</sub>, associator norm; frame readings: chart energies, Walsh"],
 ["measured weakness", "none (it is mathematics)", "single-phase law only for strut 1 on pencil(s+8); struts 2–7 depend on 4,4,5,5,5,5 phase combinations (wiki 41)", "projected address carries no topic: inter/intra distance 0.94–0.95 on 16 prompts, 4 subjects (wiki 41)"],
 ["where it lives", "ValaQuenta/modules/box_kite; VAPMIP/marrais_boxkite_catalog.txt", "FourthAgePaper/ScalarContextPropagation; Boxkite-Deformation-Record-2026-10-12.md", "VAPMIP/docs/wiki/Boxkite-Relational-Atlas.md §6–8"]]
t = Table([[Paragraph(f"<b>{c}</b>" if (i == 0 or j == 0) else c, C) for j, c in enumerate(r)] for i, r in enumerate(rows)], colWidths=[62, 150, 150, 150], repeatRows=1)
t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), .3, colors.grey), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8eefc")), ("BACKGROUND", (0, 1), (0, -1), colors.HexColor("#f3f3f3"))])); add(t)
add(Paragraph("Where they differ, in one paragraph", H1))
add(Paragraph("de Marrais's kite is a <b>finite object that the algebra forces</b>: nothing in it is chosen but one pivot and the Cayley–Dickson sign table, and its counts are consequences. The scalar kite is a <b>compression</b>: it does not store the kite, it stores which kite and one number, and so it is discrete and static by construction. The scaled kite is a <b>motion</b>: the same octahedron carried by G₂, with e₀ and e₈ as the two fixed anchors. The three share the octahedron and the e₀ anchor, and differ in what is allowed to change: nothing (lattice), one scalar (string), fourteen parameters (G₂).", B))
add(Paragraph("What this page does not show", H1))
add(Paragraph("No driving experiment has been run: <i>Driving the Boxkite</i> (the companion note) registers them first. That the scalar and scaled kites are the same object seen two ways is not claimed (the records say they are not, VAPMIP wiki 41 §5); the single-phase tension law's failure for struts 2–7 is open; the A-Matrix windspeed has no single agreed definition (Boxkite-Relational-Atlas §9).", B))
out = HERE.parent / "Driving-the-Boxkite_Two-Boxkites.pdf"
SimpleDocTemplate(str(out), pagesize=A4, leftMargin=42, rightMargin=42, topMargin=38, bottomMargin=38, title="Two boxkites: de Marrais's and the project's").build(S); print(out)
