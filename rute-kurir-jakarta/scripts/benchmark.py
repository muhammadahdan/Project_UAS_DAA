"""Benchmark algoritma: waktu eksekusi dan memori puncak terhadap ukuran input.

Jalankan:   python scripts/benchmark.py            (lengkap, sekitar 1 menit)
            python scripts/benchmark.py --quick    (cepat, untuk uji coba)

Metode: tiap pengukuran diulang beberapa kali setelah 1 kali pemanasan; yang dilaporkan
median, minimum, dan maksimum (ms). Garbage collector dimatikan selama pengukuran waktu.
Instans acak memakai seed tetap, jadi hasil jarak (km) selalu sama; waktu (ms) bergantung
pada komputer, tetapi pola pertumbuhannya sama.

Keluaran: outputs/benchmark_results.csv, outputs/benchmark_report.md,
          outputs/figures/benchmark.png
"""
import argparse
import csv
import gc
import math
import platform
import random
import statistics as st
import sys
import time
import tracemalloc
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from rute.cli import load_scenarios  # noqa: E402
from rute.dijkstra import dijkstra  # noqa: E402
from rute.graph import Graph, load_graph  # noqa: E402
from rute.tsp import held_karp, nearest_neighbor, solve, two_opt  # noqa: E402

OUT = ROOT / "outputs"
FIG = OUT / "figures"
FIG.mkdir(parents=True, exist_ok=True)


def measure(fn, repeats: int):
    """Waktu (ms) dari `repeats` pengulangan setelah 1 pemanasan."""
    fn()
    gc.collect()
    gc.disable()
    try:
        ts = []
        for _ in range(repeats):
            t = time.perf_counter()
            fn()
            ts.append((time.perf_counter() - t) * 1e3)
    finally:
        gc.enable()
    return st.median(ts), min(ts), max(ts)


def euclid_matrix(n: int, seed: int):
    rng = random.Random(seed)
    pts = [(rng.random() * 100, rng.random() * 100) for _ in range(n)]
    return [[math.dist(a, b) for b in pts] for a in pts]


def random_graph(v: int, seed: int) -> Graph:
    """Graf acak terhubung dengan E sekitar 3V (pohon acak + 2V sisi tambahan)."""
    rng = random.Random(seed)
    g = Graph()
    for i in range(v):
        g.add_node(i)
    for i in range(1, v):
        g.add_edge(i, rng.randrange(i), rng.uniform(1, 10))
    for _ in range(2 * v):
        a, b = rng.sample(range(v), 2)
        g.add_edge(a, b, rng.uniform(1, 10))
    return g


def row(group, algo, size, repeats, stats, extra=""):
    med, lo, hi = stats
    return [group, algo, size, repeats, round(med, 3), round(lo, 3), round(hi, 3), extra]


def bench_dijkstra(quick):
    sizes = (200, 800, 3200) if quick else (200, 800, 3200, 12800, 51200)
    rows = []
    for v in sizes:
        g = random_graph(v, seed=v)
        reps = 5 if v <= 12800 else 3
        rows.append(row("dijkstra", "dijkstra", v, reps, measure(lambda: dijkstra(g, 0), reps),
                        f"E={g.edge_count()}"))
        print(f"  dijkstra V={v}")
    return rows


def bench_held_karp(quick):
    ks = range(4, 14) if quick else range(4, 17)
    rows = []
    for k in ks:
        d = euclid_matrix(k + 1, seed=100 + k)
        reps = 5 if k <= 12 else 3 if k <= 14 else 2
        rows.append(row("tsp_eksak", "held_karp", k, reps, measure(lambda: held_karp(d), reps)))
        print(f"  held_karp k={k}")
    return rows


def bench_heuristic(quick):
    sizes = (25, 50, 100, 200) if quick else (25, 50, 100, 200, 300, 400)
    rows = []
    for n in sizes:
        d = euclid_matrix(n + 1, seed=200 + n)
        reps = 5
        rows.append(row("tsp_heuristik", "nn", n, reps, measure(lambda: nearest_neighbor(d), reps)))
        rows.append(row("tsp_heuristik", "nn+2opt", n, reps,
                        measure(lambda: two_opt(d, nearest_neighbor(d)), reps)))
        print(f"  nn / nn+2opt n={n}")
    return rows


def bench_scenarios(quick):
    g = load_graph(ROOT / "data" / "nodes.csv", ROOT / "data" / "edges.csv")
    sc = load_scenarios(ROOT / "data" / "scenarios.csv")
    rows = []
    for name, (depot, stops) in sc.items():
        for m in ("input", "nn", "nn2opt", "held_karp"):
            if m == "held_karp" and len(stops) > 15:
                continue
            reps = 3 if quick else 5
            km = solve(g, depot, stops, m).cost_km
            rows.append(row("pipeline", f"{name}:{m}", len(stops), reps,
                            measure(lambda: solve(g, depot, stops, m), reps), f"km={km:.3f}"))
        print(f"  skenario {name}")
    return rows


def bench_memory(quick):
    rows = []
    for k in (8, 10, 12) if quick else (8, 10, 12, 13, 14):
        d = euclid_matrix(k + 1, seed=100 + k)
        gc.collect()
        tracemalloc.start()
        held_karp(d)
        peak = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        rows.append(["memori", "held_karp", k, 1, "", "", "", f"peak_kb={peak / 1024:.1f}"])
        print(f"  memori k={k}: {peak / 1024:.0f} KB")
    return rows


def md_table(header, rows):
    L = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    L += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return L


def by(rows, group, algo=None):
    return [r for r in rows if r[0] == group and (algo is None or r[1] == algo)]


def write_outputs(rows):
    with open(OUT / "benchmark_results.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["group", "algorithm", "size", "repeats", "median_ms", "min_ms", "max_ms", "extra"])
        w.writerows(rows)

    L = ["# Laporan benchmark (dihasilkan otomatis oleh scripts/benchmark.py)", "",
         f"Python {platform.python_version()} · {platform.system()} {platform.machine()} · "
         "waktu = median dari beberapa pengulangan setelah 1 pemanasan. "
         "Angka absolut bergantung pada komputer; yang penting adalah pola pertumbuhannya.", ""]

    L += ["## 1. Held-Karp (eksak): waktu vs jumlah titik antar k", ""]
    hk = by(rows, "tsp_eksak")
    t = []
    for i, r in enumerate(hk):
        ratio = f"×{r[4] / hk[i - 1][4]:.2f}" if i else "–"
        t.append([r[2], r[3], r[4], r[5], r[6], ratio])
    L += md_table(["k", "ulangan", "median ms", "min ms", "maks ms", "naik dari k-1"], t)
    big = [float(x[5][1:]) for x in t if x[5] != "–" and x[0] >= 10]
    L += ["", f"Rata-rata kenaikan per tambahan satu titik untuk k ≥ 10: ×{st.mean(big):.2f} "
              "(teori O(k² 2ᵏ): mendekati ×2 ditambah faktor k²).", ""]

    L += ["## 2. Memori puncak Held-Karp (tracemalloc)", ""]
    mem = by(rows, "memori")
    L += md_table(["k", "memori puncak (KB)"], [[r[2], r[7].split("=")[1]] for r in mem])
    L += ["", "Tabel `dp` dan `par` berukuran k × 2ᵏ sel, sehingga memori ikut berlipat dua tiap tambah satu titik.", ""]

    L += ["## 3. Heuristik: NN dan NN + 2-opt vs ukuran n", ""]
    nn, n2 = by(rows, "tsp_heuristik", "nn"), by(rows, "tsp_heuristik", "nn+2opt")
    t = []
    for i, (a, b) in enumerate(zip(nn, n2)):
        if i:
            e1 = math.log(a[4] / nn[i - 1][4]) / math.log(a[2] / nn[i - 1][2])
            e2 = math.log(b[4] / n2[i - 1][4]) / math.log(b[2] / n2[i - 1][2])
            ex = f"{e1:.2f} / {e2:.2f}"
        else:
            ex = "–"
        t.append([a[2], a[4], b[4], ex])
    L += md_table(["n", "NN (ms)", "NN+2-opt (ms)", "eksponen empiris NN / NN+2-opt"], t)
    L += ["", "Eksponen empiris = kemiringan log-log antar dua ukuran berurutan; sekitar 2 berarti O(n²).",
          "NN murni stabil di sekitar 2. NN+2-opt tidak mulus karena jumlah pass 2-opt berbeda tiap "
          "instans (tiap ukuran memakai instans acak yang berbeda), sehingga waktunya bisa melonjak di satu "
          "ukuran tanpa berarti kompleksitasnya berubah; biaya per pass tetap O(n²).", ""]

    L += ["## 4. Dijkstra: waktu vs jumlah simpul V (E ≈ 3V)", ""]
    dj = by(rows, "dijkstra")
    t = []
    for i, r in enumerate(dj):
        if i:
            ex = f"{math.log(r[4] / dj[i - 1][4]) / math.log(r[2] / dj[i - 1][2]):.2f}"
        else:
            ex = "–"
        t.append([r[2], r[7], r[4], ex])
    L += md_table(["V", "sisi", "median ms", "eksponen empiris"], t)
    L += ["", "Eksponen sedikit di atas 1 konsisten dengan O((V+E) log V).", ""]

    L += ["## 5. Pipeline lengkap pada skenario S1–S5 (Dijkstra + solver + rekonstruksi jalur)", ""]
    t = [[r[1], r[2], r[4], r[7].split("=")[1]] for r in by(rows, "pipeline")]
    L += md_table(["skenario:metode", "k", "median ms", "jarak km"], t)
    L += [""]
    (OUT / "benchmark_report.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def write_figure(rows):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    hk = by(rows, "tsp_eksak")
    axes[0].semilogy([r[2] for r in hk], [r[4] for r in hk], "o-", color="#c0392b")
    axes[0].set_title("Held-Karp: eksponensial")
    axes[0].set_xlabel("Jumlah titik antar k")
    axes[0].set_ylabel("Waktu median (ms, skala log)")
    axes[0].grid(alpha=0.3, which="both")
    for name, algo, style in (("NN", "nn", "^-"), ("NN + 2-opt", "nn+2opt", "s-")):
        pts = by(rows, "tsp_heuristik", algo)
        axes[1].loglog([r[2] for r in pts], [r[4] for r in pts], style, label=name)
    dj = by(rows, "dijkstra")
    axes[1].loglog([r[2] for r in dj], [r[4] for r in dj], "d-", label="Dijkstra (V simpul)")
    axes[1].set_title("Heuristik dan Dijkstra: polinomial")
    axes[1].set_xlabel("Ukuran input (n atau V)")
    axes[1].set_ylabel("Waktu median (ms)")
    axes[1].grid(alpha=0.3, which="both")
    axes[1].legend()
    fig.tight_layout()
    fig.savefig(FIG / "benchmark.png", dpi=160)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description="Benchmark Dijkstra, Held-Karp, NN, 2-opt")
    ap.add_argument("--quick", action="store_true", help="ukuran lebih kecil, untuk uji coba cepat")
    quick = ap.parse_args().quick
    rows = []
    for title, fn in (("Dijkstra", bench_dijkstra), ("Held-Karp", bench_held_karp),
                      ("NN dan 2-opt", bench_heuristic), ("Skenario S1-S5", bench_scenarios),
                      ("Memori", bench_memory)):
        print(f"[{title}]")
        rows += fn(quick)
    write_outputs(rows)
    write_figure(rows)
    print("selesai: outputs/benchmark_results.csv, outputs/benchmark_report.md, outputs/figures/benchmark.png")


if __name__ == "__main__":
    main()
