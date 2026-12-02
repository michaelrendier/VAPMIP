"""edge_audit.py — print a seeded random sample of edges with their sentence for HAND judging (seed 20261201)."""
import random, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[1]))
import textkit as tk, edge_reader as er, edge_pilot_lib as lib
reg, n = sys.argv[1], int(sys.argv[2])
E = lib.edges(reg); random.Random(20261201).shuffle(E)
for i, e in enumerate(E[:n]): print(f"{i:02d} {e['pattern']} [{e['x']}] -{e['rel']}-> [{e['y']}]  | {e['evidence'][:170]}")
