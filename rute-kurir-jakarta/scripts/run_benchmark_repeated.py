"""Benchmark runtime berulang (review poin 7): >= 10 pengulangan per konfigurasi + warm-up.

Jalankan di perangkat yang sama dengan yang dilaporkan pada naskah:
    python scripts/run_benchmark_repeated.py            # 10 pengulangan, 2 warm-up (sekitar 2-4 menit)
    python scripts/run_benchmark_repeated.py --repeats 15

Keluaran (folder outputs/):
  benchmark_env.txt       - OS, CPU, versi Python, jumlah pengulangan, tanggal
  benchmark_raw.csv       - waktu tiap pengulangan (ms) per konfigurasi dan komponen
  benchmark_summary.csv   - mean, SD, median, min, maks per konfigurasi dan komponen
Data masukan dibangkitkan SEKALI per konfigurasi dengan seed tetap; hanya pemanggilan algoritma
yang diukur (pembangkitan data dan pembentukan matriks jarak acak TIDAK termasuk waktu).
Variasi antar-instans (hasil run_experiments.py) dipisahkan dari variasi antar-pengulangan (di sini).
"""
import argparse
import csv
import datetime
import math
import platform
import random
import statistics as st
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from rute.cli import load_scenarios  # noqa: E402
from rute.dijkstra import dijkstra  # noqa: E402
from rute.graph import Graph, load_graph  # noqa: E402
from rute.tsp import (build_matrix, expand_road_path, held_karp, nearest_neighbor,  # noqa: E402
                      tour_cost, two_opt, validate_stops)


def measure(fn, repeats, warmup):
    for _ in range(warmup):
        fn()
    out = []
    for _ in range(repeats):
        t = time.perf_counter()
        fn()
        out.append((time.perf_counter() - t) * 1e3)
    return out


def euclid(n, side, seed):
    rng = random.Random(seed)
    pts = [(rng.random() * side, rng.random() * side) for _ in range(n)]
    return [[math.dist(a, b) for b in pts] for a in pts]


def random_graph(v, seed):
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repeats", type=int, default=10)
    ap.add_argument("--warmup", type=int, default=2)
    ap.add_argument("--out", default=str(ROOT / "outputs"))
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    raw = []  # (kelompok, konfigurasi, komponen, pengulangan, ms)

    def add(group, conf, comp, times):
        for i, t in enumerate(times, 1):
            raw.append((group, conf, comp, i, round(t, 4)))
        print(f"{group:10s} {conf:12s} {comp:14s} median={st.median(times):9.3f} ms", flush=True)

    # A. Held-Karp (matriks Euclid acak, sisi 50)
    for k in range(6, 17):
        d = euclid(k + 1, 50, 5000 + k)
        add("held_karp", f"k={k}", "solver", measure(lambda: held_karp(d), a.repeats, a.warmup))
    # B. NN dan 2-opt (matriks Euclid acak, sisi 100)
    for n in (25, 50, 100, 200, 300, 400):
        d = euclid(n + 1, 100, 6000 + n)
        add("heuristik", f"n={n}", "nn", measure(lambda: nearest_neighbor(d), a.repeats, a.warmup))
        nn = nearest_neighbor(d)
        add("heuristik", f"n={n}", "2opt_dari_nn", measure(lambda: two_opt(d, nn), a.repeats, a.warmup))
        add("heuristik", f"n={n}", "nn+2opt", measure(lambda: two_opt(d, nearest_neighbor(d)), a.repeats, a.warmup))
    # C. Dijkstra (graf acak E ~ 3V, bobot U(1,10), sumber simpul 0)
    for v in (200, 800, 3200, 12800, 51200):
        g = random_graph(v, 7000 + v)
        add("dijkstra", f"V={v}", "satu_sumber", measure(lambda: dijkstra(g, 0), a.repeats, a.warmup))
    # D. Pipeline pada skenario S1-S5: preprocessing / solver / rekonstruksi jalur
    g = load_graph(ROOT / "data" / "nodes.csv", ROOT / "data" / "edges.csv")
    for name, (depot, stops) in load_scenarios(ROOT / "data" / "scenarios.csv").items():
        methods = ["nn2opt"] + (["held_karp"] if len(stops) <= 15 else [])
        for m in methods:
            pre, sol, rec = [], [], []
            for i in range(a.warmup + a.repeats):
                t0 = time.perf_counter()
                clean = validate_stops(g, depot, stops)
                nodes = [depot] + clean
                d, prevs = build_matrix(g, nodes)
                t1 = time.perf_counter()
                tour = held_karp(d)[1] if m == "held_karp" else two_opt(d, nearest_neighbor(d))[0]
                t2 = time.perf_counter()
                expand_road_path(prevs, nodes, tour)
                t3 = time.perf_counter()
                if i >= a.warmup:
                    pre.append((t1 - t0) * 1e3)
                    sol.append((t2 - t1) * 1e3)
                    rec.append((t3 - t2) * 1e3)
            add("pipeline", f"{name}-{m}", "preprocessing", pre)
            add("pipeline", f"{name}-{m}", "solver", sol)
            add("pipeline", f"{name}-{m}", "rekonstruksi", rec)

    with open(out / "benchmark_raw.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["kelompok", "konfigurasi", "komponen", "pengulangan", "ms"])
        w.writerows(raw)
    keys = list(dict.fromkeys((r[0], r[1], r[2]) for r in raw))
    sd = lambda v: st.stdev(v) if len(v) > 1 else float("nan")
    with open(out / "benchmark_summary.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["kelompok", "konfigurasi", "komponen", "n", "mean_ms", "sd_ms", "median_ms", "min_ms", "max_ms"])
        for key in keys:
            v = [r[4] for r in raw if (r[0], r[1], r[2]) == key]
            w.writerow([*key, len(v), f"{st.mean(v):.4f}", f"{sd(v):.4f}", f"{st.median(v):.4f}",
                        f"{min(v):.4f}", f"{max(v):.4f}"])
    (out / "benchmark_env.txt").write_text(
        f"tanggal: {datetime.datetime.now().isoformat(timespec='seconds')}\n"
        f"OS: {platform.platform()}\nCPU: {platform.processor()}\n"
        f"Python: {sys.version}\npengulangan: {a.repeats}, warm-up: {a.warmup}\n"
        f"Catatan: isi manual spesifikasi RAM dan mode daya laptop.\n", encoding="utf-8")
    print("selesai ->", out)


if __name__ == "__main__":
    main()
