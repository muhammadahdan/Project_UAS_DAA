# Optimasi Rute Kurir Last-Mile Jakarta

Proyek UAS **INF203 – Desain dan Analisis Algoritma**.
Menyusun urutan pengantaran kurir (satu depo, *k* titik antar, kembali ke depo) dengan jarak terpendek, memakai tiga algoritma yang **ditulis sendiri** (hanya pustaka standar Python):

| Algoritma | Peran | Kompleksitas |
|---|---|---|
| **Dijkstra** (binary heap) | Jarak terpendek antar titik pada graf jalan → matriks jarak | O((V+E) log V) per sumber |
| **Held-Karp** (DP bitmask) | Urutan kunjungan **optimal**, k ≤ 15 | O(k² 2ᵏ) waktu, O(k 2ᵏ) ruang |
| **Nearest Neighbor + 2-opt** | Urutan kunjungan cepat, k besar | O(k²) per pass |

> Data **sintetis** (42 lokasi Jakarta, ruas buatan). Hasil menggambarkan perilaku algoritma, bukan jarak jalan nyata.

## Hasil singkat (85 instans acak, k = 5…15)

| Metode | Selisih rata-rata dari optimum | Optimal ditemukan |
|---|---|---|
| Nearest Neighbor | 12,61% | – |
| NN + 2-opt | 1,03% | 63/85 |
| Held-Karp | 0% | 85/85 |

Rute Held-Karp rata-rata **37,1% lebih pendek** dari urutan masukan. Waktu: Held-Karp 381 ms (15 titik); NN+2-opt 1,5 ms (41 titik).

## Benchmark (waktu dan memori vs ukuran input)

Dijalankan dengan `python scripts/benchmark.py` (median dari beberapa pengulangan setelah pemanasan). Angka dari satu mesin cloud; polanya yang penting.

| Algoritma | Temuan |
|---|---|
| Held-Karp | Eksponensial: k=10 → 5,1 ms, k=14 → 159 ms, k=16 → 821 ms (rata-rata ×2,35 per tambahan satu titik). Memori puncak ikut berlipat dua: 410 KB (k=10) → 8,3 MB (k=14). |
| Nearest Neighbor | Polinomial, eksponen empiris ≈ 2 (O(n²)): 400 titik → 9,4 ms. |
| NN + 2-opt | Polinomial: 400 titik → 72,7 ms. Waktunya tidak mulus karena jumlah pass 2-opt berbeda antar instans. |
| Dijkstra | Mendekati O(V log V): V naik ×256 (200 → 51.200) waktu 0,195 → 212,6 ms. |

Laporan lengkap: `outputs/benchmark_report.md`. Grafik: `outputs/figures/benchmark.png`.

## Mulai cepat

```bash
git clone https://github.com/muhammadahdan/Project_UAS_DAA
cd Project_UAS_DAA                                    # Jika belum masuk ke dalam folder Project_UAS_DAA
cd rute-kurir-jakarta
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt                       # matplotlib, pytest (Python 3.10+)

python -m pytest -q                                   # 41 tes
python -m rute.cli --scenario S2 --method auto        # Held-Karp: 122,613 km
python -m rute.cli --scenario S4 --method auto        # NN+2-opt: 155,742 km
python -m rute.cli --stops 3,8,15,22 --plot outputs/figures/rute_custom.png
python scripts/benchmark.py                           # benchmark waktu dan memori (~15 detik)
```

Opsi `--method`: `auto` (k ≤ 15 → held_karp, selainnya nn2opt), `held_karp`, `nn`, `nn2opt`, `input` (baseline), `brute` (≤ 9 titik).
Skenario `S1…S5` (6, 10, 13, 25, 41 titik) ada di `data/scenarios.csv`.

Semua perintah dijalankan dari folder yang berisi `README.md` ini.

## Struktur file

```
Project_UAS_DAA/
└── rute-kurir-jakarta/
    │
    ├── README.md                      Halaman ini
    ├── requirements.txt               Paket tambahan: matplotlib, pytest
    ├── pytest.ini                     Pengaturan pytest
    ├── LICENSE                        Lisensi MIT
    ├── .gitignore                     Berkas yang tidak ikut Git
    │
    ├── data/                          Data masukan (sintetis, deterministik)
    │   ├── nodes.csv                  42 lokasi: id, nama, lat, lon, peran (0 = depo)
    │   ├── edges.csv                  79 ruas jalan: simpul asal, tujuan, jarak km
    │   └── scenarios.csv              Skenario S1–S5 (6, 10, 13, 25, 41 titik)
    │
    ├── rute/                          Kode sumber algoritma (D04)
    │   ├── __init__.py                Penanda paket Python
    │   ├── graph.py                   Struktur graf (adjacency list), haversine, pembaca CSV
    │   ├── dijkstra.py                Algoritma 1: Dijkstra dengan heap + rekonstruksi jalur
    │   ├── tsp.py                     Algoritma 2 & 3: Held-Karp, Nearest Neighbor, 2-opt,
    │   │                              brute force pembanding, validasi masukan, solve()
    │   ├── data.py                    Daftar 42 lokasi, pembangkit ruas dan skenario
    │   ├── cli.py                     Antarmuka baris perintah (python -m rute.cli)
    │   └── viz.py                     Menggambar peta rute (matplotlib)
    │
    ├── tests/                         Pengujian otomatis (D08): 23 fungsi, 41 kasus
    │   ├── conftest.py                Pembantu: graf acak, Floyd-Warshall sebagai pembanding
    │   ├── test_dijkstra.py           TC01–TC06: Dijkstra vs Floyd-Warshall, kasus batas
    │   ├── test_tsp.py                TC07–TC20: Held-Karp vs brute force, 2-opt, input tidak valid
    │   └── test_cli.py                TC21–TC23: antarmuka baris perintah
    │
    ├── scripts/                       Pembuat hasil (bisa dijalankan ulang)
    │   ├── generate_data.py           Membuat data/*.csv
    │   ├── make_traces.py             Membuat outputs/trace/*.txt
    │   ├── run_experiments.py         Eksperimen kualitas (85 instans), membuat CSV dan grafik
    │   ├── benchmark.py               Benchmark waktu dan memori vs ukuran input
    │   └── make_flowchart.py          Menggambar diagram alur solusi
    │
    ├── outputs/                       Hasil eksekusi nyata (D05, D06, D08)
    │   ├── experiment_comparison.csv  Data mentah: 85 instans, biaya tiap metode dan waktu
    │   ├── experiment_summary.csv     Ringkasan per k (5–15): rata-rata selisih, maksimum
    │   ├── experiment_scaling.csv     Waktu vs ukuran input (Held-Karp, NN, 2-opt, Dijkstra)
    │   ├── experiment_scenarios.csv   Hasil S1–S5: km dan ms per metode
    │   ├── experiment_report.md       Gabungan tabel eksperimen dalam satu berkas
    │   ├── benchmark_results.csv      Benchmark: median/min/maks waktu per algoritma dan ukuran
    │   ├── benchmark_report.md        Laporan benchmark: waktu, kenaikan per titik, memori, eksponen
    │   ├── test_evidence.txt          Hasil pytest -v final (semua lulus)
    │   ├── bug_evidence/
    │   │   ├── run1_draft_pertama.txt       Tes pada draf awal (6 tes gagal)
    │   │   └── run2_setelah_perbaikan.txt   Tes setelah perbaikan (semua lulus)
    │   ├── figures/
    │   │   ├── diagram_alur.png       Diagram alur solusi
    │   │   ├── gap_vs_k.png           Selisih NN dan NN+2-opt terhadap optimum
    │   │   ├── waktu_vs_ukuran.png    Waktu vs jumlah titik (skala log)
    │   │   ├── benchmark.png          Grafik benchmark: Held-Karp vs heuristik dan Dijkstra
    │   │   ├── rute_S2.png            Peta rute S2 (Held-Karp, 10 titik)
    │   │   └── rute_S4.png            Peta rute S4 (NN+2-opt, 25 titik)
    │   └── trace/
    │       ├── dijkstra_graf_kecil.txt    Trace Dijkstra graf 4 simpul (bisa dicek tangan)
    │       ├── dijkstra_jakarta.txt       Trace Dijkstra dari depo pada graf Jakarta
    │       ├── held_karp_4_titik.txt      Pengisian tabel DP Held-Karp, 4 titik
    │       └── nn_2opt_S4.txt             Langkah pertukaran 2-opt pada skenario S4
    │
    └── docs/                          Dokumen UAS
        ├── D01_analisis_kasus.md
        ├── D02_matriks_masalah_algoritma.md
        ├── D03_desain_solusi.md
        ├── D06_trace_dan_kompleksitas.md
        ├── D07_analisis_komparatif.md
        ├── D08_test_plan_dan_evidence.md
        ├── D09_laporan_teknis.md / .pdf
        ├── D10_slide_presentasi.pptx
        ├── D10_pembagian_tugas_dan_demo.md
        ├── D11_naskah_jitus.md / .docx
        ├── D12_artikel_medium.md
        ├── D12_linkedin_dan_bukti_publikasi.md
        └── D13_checklist_pengumpulan.md
```

### Alur kerja antar-folder

```
data/  ──►  rute/  ──►  outputs/
(graf +     (Dijkstra,  (hasil, trace,
skenario)   Held-Karp,   grafik, benchmark)
            2-opt)
              ▲
          tests/ membuktikan kebenaran
          docs/  menjelaskan semuanya
```

## Mereproduksi semua hasil

```bash
python scripts/generate_data.py      # data/*.csv (deterministik, seed tetap)
python scripts/make_traces.py        # outputs/trace/*.txt
python scripts/run_experiments.py    # outputs/experiment_*.csv|md + gambar (~10 detik)
python scripts/benchmark.py          # outputs/benchmark_*.csv|md + grafik (~15 detik)
python scripts/make_flowchart.py     # outputs/figures/diagram_alur.png
```

Angka jarak (km) selalu sama; angka waktu (ms) bergantung pada komputer.

## Dokumen UAS

| Kode | Berkas |
|---|---|
| D01 | `docs/D01_analisis_kasus.md` |
| D02 | `docs/D02_matriks_masalah_algoritma.md` |
| D03 | `docs/D03_desain_solusi.md` |
| D04 | `rute/` (source code) |
| D05 | `data/`, `outputs/experiment_*.csv`, `outputs/benchmark_*.csv` |
| D06 | `docs/D06_trace_dan_kompleksitas.md`, `outputs/trace/` |
| D07 | `docs/D07_analisis_komparatif.md` |
| D08 | `docs/D08_test_plan_dan_evidence.md`, `outputs/test_evidence.txt`, `outputs/bug_evidence/` |
| D09 | `docs/D09_laporan_teknis.pdf` (+ sumber `.md`) |
| D10 | `docs/D10_slide_presentasi.pptx`, `docs/D10_pembagian_tugas_dan_demo.md` |
| D11 | `docs/D11_naskah_jitus.docx` (+ `.md`) |
| D12 | `docs/D12_artikel_medium.md`, `docs/D12_linkedin_dan_bukti_publikasi.md` |
| D13 | `docs/D13_checklist_pengumpulan.md` |

## Keterbatasan

Satu kendaraan tanpa kapasitas/jendela waktu/lalu lintas; Held-Karp tidak layak di atas ±20 titik; 2-opt hanya optimum lokal. Selengkapnya di D09 §7.

## Lisensi

MIT (lihat `LICENSE`).
