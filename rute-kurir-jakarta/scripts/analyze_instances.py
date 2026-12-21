"""Bukti per instans (review poin 1, 3, 5, 10): 85 instans perbandingan heuristik.

Membangkitkan ulang 85 instans dengan seed yang sama seperti scripts/run_experiments.py
(seed = 1000 + k), lalu menulis:
  outputs/per_instance_results.csv  - 85 baris: ID, k, seed, daftar titik, biaya, gap, status optimum,
                                      jumlah sweep & pertukaran 2-opt, status berhenti, uji optimum lokal
  outputs/per_k_stats.csv           - per k: n, mean, median, SD, maks gap NN dan NN+2-opt, jumlah optimum
Biaya bersifat deterministik (tidak bergantung perangkat). Waktu TIDAK diukur di sini.
Jalankan: python scripts/analyze_instances.py
"""
import csv
import random
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from rute.graph import load_graph  # noqa: E402
from rute.tsp import build_matrix, held_karp, nearest_neighbor, tour_cost, two_opt  # noqa: E402

TOL = 1e-9          # toleransi relatif kesamaan biaya (selisih numerik riil ~1e-14 km)
EPS = 1e-9          # ambang perbaikan 2-opt, sama dengan rute/tsp.py
MAX_PASSES = 1000


def has_improving_swap(d, t):
    n = len(t)
    for i in range(1, n - 1):
        for j in range(i + 1, n):
            a, b, c, e = t[i - 1], t[i], t[j], t[(j + 1) % n]
            if d[a][c] + d[b][e] - d[a][b] - d[c][e] < -EPS:
                return True
    return False


def main():
    g = load_graph(ROOT / "data" / "nodes.csv", ROOT / "data" / "edges.csv")
    rows = []
    for k in range(5, 16):
        reps = 10 if k <= 11 else 5 if k <= 13 else 3 if k == 14 else 2
        rng = random.Random(1000 + k)
        for r in range(reps):
            stops = rng.sample(range(1, 42), k)
            d, _ = build_matrix(g, [0] + stops)
            opt, _ = held_karp(d)
            nn = nearest_neighbor(d)
            t2, s = two_opt(d, nn, eps=EPS, max_passes=MAX_PASSES)
            c_in = tour_cost(d, list(range(k + 1)))
            c_nn, c_2 = tour_cost(d, nn), tour_cost(d, t2)
            rows.append(dict(
                id=f"K{k:02d}-{r}", k=k, seed=1000 + k, instance=r, stops=" ".join(map(str, stops)),
                cost_input=c_in, cost_nn=c_nn, cost_nn2opt=c_2, cost_optimal=opt,
                gap_nn_pct=(c_nn - opt) / opt * 100, gap_nn2opt_pct=(c_2 - opt) / opt * 100,
                saving_vs_input_pct=(c_in - opt) / c_in * 100,
                nn_is_optimal=c_nn - opt <= TOL * opt, nn2opt_is_optimal=c_2 - opt <= TOL * opt,
                sweeps=s["passes"], swaps=s["swaps"], stopped_by=("cap" if s["passes"] >= MAX_PASSES else "convergence"),
                local_optimum=not has_improving_swap(d, t2)))
    out = ROOT / "outputs"
    with open(out / "per_instance_results.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.6f}" if isinstance(v, float) else v) for k, v in r.items()})
    sd = lambda v: st.stdev(v) if len(v) > 1 else float("nan")
    head = ["k", "n", "nn_mean", "nn_median", "nn_sd", "nn_max", "nn_optimal",
            "nn2opt_mean", "nn2opt_median", "nn2opt_sd", "nn2opt_max", "nn2opt_optimal",
            "sweeps_mean", "sweeps_max", "swaps_mean", "saving_mean_pct"]
    with open(out / "per_k_stats.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(head)
        for k in [*range(5, 16), "ALL"]:
            rs = rows if k == "ALL" else [r for r in rows if r["k"] == k]
            a = [r["gap_nn_pct"] for r in rs]
            b = [r["gap_nn2opt_pct"] for r in rs]
            w.writerow([k, len(rs), *(f"{x:.2f}" for x in (st.mean(a), st.median(a), sd(a), max(a))),
                        sum(r["nn_is_optimal"] for r in rs),
                        *(f"{x:.2f}" for x in (st.mean(b), st.median(b), sd(b), max(b))),
                        sum(r["nn2opt_is_optimal"] for r in rs),
                        f"{st.mean(r['sweeps'] for r in rs):.2f}", max(r["sweeps"] for r in rs),
                        f"{st.mean(r['swaps'] for r in rs):.2f}",
                        f"{st.mean(r['saving_vs_input_pct'] for r in rs):.2f}"])
    print(f"{len(rows)} instans; dibatasi cap: {sum(r['stopped_by']=='cap' for r in rows)}; "
          f"semua optimum lokal: {all(r['local_optimum'] for r in rows)}")


if __name__ == "__main__":
    main()
