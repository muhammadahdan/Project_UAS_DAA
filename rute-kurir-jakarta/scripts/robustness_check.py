"""Uji ketahanan (review poin 3): (A) instans k=14 dan k=15 tambahan pada graf dasar,
(B) graf dengan seed bobot independen (faktor kelokan U(1,2;1,6) diundi ulang).
Topologi 3-tetangga-terdekat tidak bergantung seed, jadi (B) menguji ketahanan terhadap bobot ruas.
Biaya deterministik. Keluaran: outputs/robustness_results.csv dan ringkasan di layar.
Jalankan: python scripts/robustness_check.py
"""
import csv
import random
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from rute.data import LOCATIONS, build_edges  # noqa: E402
from rute.graph import Graph  # noqa: E402
from rute.tsp import build_matrix, held_karp, nearest_neighbor, tour_cost, two_opt  # noqa: E402

TOL = 1e-9
GRAPH_SEEDS = [1, 2, 3, 4, 5]
KS_B = (8, 12, 15)
N_B = 5


def make_graph(seed):
    g = Graph()
    for i, name, lat, lon in LOCATIONS:
        g.add_node(i, name, lat, lon)
    for u, v, w in build_edges(seed=seed):
        g.add_edge(u, v, w)
    return g


def run(g, stops):
    d, _ = build_matrix(g, [0] + stops)
    opt, _ = held_karp(d)
    nn = nearest_neighbor(d)
    t2, _ = two_opt(d, nn)
    return opt, tour_cost(d, nn), tour_cost(d, t2)


def main():
    rows = []
    g42 = make_graph(42)
    for k, n in ((14, 5), (15, 5)):
        rng = random.Random(2000 + k)
        for r in range(n):
            stops = rng.sample(range(1, 42), k)
            rows.append(("A", 42, k, r, *run(g42, stops)))
    for gs in GRAPH_SEEDS:
        g = make_graph(gs)
        for k in KS_B:
            rng = random.Random(3000 + gs * 100 + k)
            for r in range(N_B):
                stops = rng.sample(range(1, 42), k)
                rows.append(("B", gs, k, r, *run(g, stops)))
    with open(ROOT / "outputs" / "robustness_results.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["set", "graph_seed", "k", "instance", "cost_optimal", "cost_nn", "cost_nn2opt",
                    "gap_nn_pct", "gap_nn2opt_pct", "nn2opt_is_optimal"])
        for s, gs, k, r, o, a, b in rows:
            w.writerow([s, gs, k, r, o, a, b, (a - o) / o * 100, (b - o) / o * 100, b - o <= TOL * o])
    for s, label in (("A", "A: tambahan k=14,15 (graf seed 42)"), ("B", "B: graf seed 1-5, k=8,12,15")):
        sub = [r for r in rows if r[0] == s]
        gn = [(r[5] - r[4]) / r[4] * 100 for r in sub]
        g2 = [(r[6] - r[4]) / r[4] * 100 for r in sub]
        print(label, "n=%d" % len(sub),
              "NN mean %.2f med %.2f max %.2f | 2opt mean %.2f med %.2f max %.2f | opt %d/%d" % (
                  st.mean(gn), st.median(gn), max(gn), st.mean(g2), st.median(g2), max(g2),
                  sum(1 for x in g2 if x <= 1e-7), len(sub)))
    allr = rows
    g2 = [(r[6] - r[4]) / r[4] * 100 for r in allr]
    print("gabungan n=%d, 2opt mean %.2f max %.2f" % (len(allr), st.mean(g2), max(g2)))


if __name__ == "__main__":
    main()
