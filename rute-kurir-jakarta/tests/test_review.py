"""Tes tambahan dari hasil review (TC24-TC33): tie-breaking, cap 2-opt, toleransi, konsistensi jalur."""
import math
import random

import pytest

from rute.cli import load_scenarios
from rute.dijkstra import dijkstra
from rute.graph import Graph
from rute.tsp import brute_force, held_karp, nearest_neighbor, solve, tour_cost, two_opt

from conftest import DATA, random_graph


def rand_matrix(n, seed):
    rng = random.Random(seed)
    pts = [(rng.random() * 50, rng.random() * 50) for _ in range(n)]
    return [[math.dist(a, b) for b in pts] for a in pts]


def test_TC24_nn_tie_break_indeks_terkecil():
    """Jarak sama semua -> NN deterministik memilih indeks terkecil."""
    n = 5
    d = [[0.0 if i == j else 1.0 for j in range(n)] for i in range(n)]
    assert nearest_neighbor(d) == [0, 1, 2, 3, 4]


def test_TC25_cap_two_opt_berhenti_dan_tetap_valid():
    """Batas putaran dihormati: max_passes=1 -> tepat 1 putaran, tur valid, biaya tidak naik."""
    d = rand_matrix(12, 3)
    t0 = list(range(12))
    t, st = two_opt(d, t0, max_passes=1)
    assert st["passes"] == 1
    assert sorted(t) == list(range(12)) and t[0] == 0
    assert tour_cost(d, t) <= tour_cost(d, t0) + 1e-9


@pytest.mark.parametrize("seed", range(6))
def test_TC26_two_opt_konvergen_dan_tanpa_pertukaran_memperbaiki(seed):
    """Setelah berhenti karena konvergensi tidak ada pertukaran 2-opt yang memenuhi kriteria."""
    d = rand_matrix(14, seed)
    t, st = two_opt(d, nearest_neighbor(d))
    assert st["passes"] < 1000
    n = len(t)
    for i in range(1, n - 1):
        for j in range(i + 1, n):
            a, b, c, e = t[i - 1], t[i], t[j], t[(j + 1) % n]
            assert d[a][c] + d[b][e] - d[a][b] - d[c][e] >= -1e-9


def test_TC27_two_opt_abaikan_perbaikan_di_bawah_epsilon():
    """Perbaikan hanya 1e-12 (di bawah eps=1e-9) tidak diterima."""
    d = [[0, 1, 2, 3], [1, 0, 1, 2], [2, 1, 0, 1], [3, 2, 1, 0]]
    d = [[float(x) for x in r] for r in d]
    d[1][3] = d[3][1] = 2.0
    t, st = two_opt(d, [0, 1, 2, 3])
    assert st["swaps"] == 0 and t == [0, 1, 2, 3]


def test_TC28_held_karp_seri_biaya_sama_dengan_brute_force():
    """Semua jarak sama -> banyak tur optimal; biaya HK = brute force = n."""
    n = 7
    d = [[0.0 if i == j else 1.0 for j in range(n)] for i in range(n)]
    c, t = held_karp(d)
    assert math.isclose(c, n) and math.isclose(brute_force(d)[0], n)
    assert sorted(t) == list(range(n))


def test_TC29_dijkstra_dua_jalur_sama_panjang():
    """Dua jalur terpendek sama panjang: jarak benar apa pun predecessor yang dipilih."""
    g = Graph()
    for i in range(4):
        g.add_node(i)
    g.add_edge(0, 1, 2.0)
    g.add_edge(0, 2, 2.0)
    g.add_edge(1, 3, 3.0)
    g.add_edge(2, 3, 3.0)
    dist, prev = dijkstra(g, 0)
    assert dist[3] == 5.0 and prev[3] in (1, 2)


@pytest.mark.parametrize("name,method", [(n, m) for n in ["S1", "S2", "S3", "S4", "S5"] for m in ["nn2opt", "held_karp"]
                                         if not (m == "held_karp" and n in ("S4", "S5"))])
def test_TC30_jumlah_ruas_jalur_sama_dengan_biaya_tur(jakarta, name, method):
    """Jumlah bobot ruas pada jalur fisik == biaya tur (Held-Karp hanya untuk k <= 15)."""
    depot, stops = load_scenarios(DATA / "scenarios.csv")[name]
    r = solve(jakarta, depot, stops, method)
    w = {(u, v): x for u in jakarta.adj for v, x in jakarta.adj[u]}
    total = sum(w[(a, b)] for a, b in zip(r.road_path, r.road_path[1:]))
    assert math.isclose(total, r.cost_km, abs_tol=1e-6)
    assert r.road_path[0] == r.road_path[-1] == depot


def test_TC31_urutan_layanan_memuat_tiap_tujuan_sekali(jakarta):
    """Urutan pelayanan = permutasi tujuan; jalur fisik boleh melewati titik lain."""
    depot, stops = load_scenarios(DATA / "scenarios.csv")["S2"]
    r = solve(jakarta, depot, stops, "held_karp")
    assert sorted(r.order[1:]) == sorted(stops) and r.order[0] == depot


def test_TC32_graf_terputus_ditolak():
    g = random_graph(6, 3, 1)
    g.add_node(99, "terpencil")
    with pytest.raises(ValueError):
        solve(g, 0, [1, 99])


def test_TC33_hasil_deterministik_untuk_masukan_sama(jakarta):
    depot, stops = load_scenarios(DATA / "scenarios.csv")["S4"]
    a = solve(jakarta, depot, stops, "nn2opt")
    b = solve(jakarta, depot, stops, "nn2opt")
    assert a.order == b.order and a.cost_km == b.cost_km
