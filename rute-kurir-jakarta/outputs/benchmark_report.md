# Laporan benchmark (dihasilkan otomatis oleh scripts/benchmark.py)

Python 3.13.18 · Linux x86_64 · waktu = median dari beberapa pengulangan setelah 1 pemanasan. Angka absolut bergantung pada komputer; yang penting adalah pola pertumbuhannya.

## 1. Held-Karp (eksak): waktu vs jumlah titik antar k

| k | ulangan | median ms | min ms | maks ms | naik dari k-1 |
|---|---|---|---|---|---|
| 4 | 5 | 0.021 | 0.019 | 0.052 | – |
| 5 | 5 | 0.051 | 0.047 | 0.106 | ×2.43 |
| 6 | 5 | 0.14 | 0.133 | 0.159 | ×2.75 |
| 7 | 5 | 0.36 | 0.324 | 0.368 | ×2.57 |
| 8 | 5 | 0.837 | 0.811 | 0.91 | ×2.33 |
| 9 | 5 | 2.124 | 2.11 | 2.212 | ×2.54 |
| 10 | 5 | 5.155 | 5.114 | 5.284 | ×2.43 |
| 11 | 5 | 12.189 | 12.113 | 12.602 | ×2.36 |
| 12 | 5 | 28.84 | 28.625 | 29.487 | ×2.37 |
| 13 | 3 | 68.381 | 68.217 | 68.685 | ×2.37 |
| 14 | 3 | 158.247 | 157.8 | 160.715 | ×2.31 |
| 15 | 2 | 367.531 | 365.838 | 369.223 | ×2.32 |
| 16 | 2 | 834.704 | 830.896 | 838.511 | ×2.27 |

Rata-rata kenaikan per tambahan satu titik untuk k ≥ 10: ×2.35 (teori O(k² 2ᵏ): mendekati ×2 ditambah faktor k²).

## 2. Memori puncak Held-Karp (tracemalloc)

| k | memori puncak (KB) |
|---|---|
| 8 | 89.0 |
| 10 | 410.1 |
| 12 | 1857.3 |
| 13 | 3940.0 |
| 14 | 8331.6 |

Tabel `dp` dan `par` berukuran k × 2ᵏ sel, sehingga memori ikut berlipat dua tiap tambah satu titik.

## 3. Heuristik: NN dan NN + 2-opt vs ukuran n

| n | NN (ms) | NN+2-opt (ms) | eksponen empiris NN / NN+2-opt |
|---|---|---|---|
| 25 | 0.042 | 0.211 | – |
| 50 | 0.154 | 0.578 | 1.87 / 1.45 |
| 100 | 0.561 | 2.298 | 1.87 / 1.99 |
| 200 | 2.13 | 9.563 | 1.92 / 2.06 |
| 300 | 5.021 | 43.643 | 2.11 / 3.74 |
| 400 | 9.125 | 73.901 | 2.08 / 1.83 |

Eksponen empiris = kemiringan log-log antar dua ukuran berurutan; sekitar 2 berarti O(n²).
NN murni stabil di sekitar 2. NN+2-opt tidak mulus karena jumlah pass 2-opt berbeda tiap instans (tiap ukuran memakai instans acak yang berbeda), sehingga waktunya bisa melonjak di satu ukuran tanpa berarti kompleksitasnya berubah; biaya per pass tetap O(n²).

## 4. Dijkstra: waktu vs jumlah simpul V (E ≈ 3V)

| V | sisi | median ms | eksponen empiris |
|---|---|---|---|
| 200 | E=599 | 0.175 | – |
| 800 | E=2399 | 0.934 | 1.21 |
| 3200 | E=9599 | 4.958 | 1.20 |
| 12800 | E=38399 | 28.314 | 1.26 |
| 51200 | E=153599 | 217.647 | 1.47 |

Eksponen sedikit di atas 1 konsisten dengan O((V+E) log V).

## 5. Pipeline lengkap pada skenario S1–S5 (Dijkstra + solver + rekonstruksi jalur)

| skenario:metode | k | median ms | jarak km |
|---|---|---|---|
| S1:input | 6 | 0.195 | 87.293 |
| S1:nn | 6 | 0.182 | 77.138 |
| S1:nn2opt | 6 | 0.214 | 72.823 |
| S1:held_karp | 6 | 0.318 | 72.823 |
| S2:input | 10 | 0.301 | 159.614 |
| S2:nn | 10 | 0.291 | 146.995 |
| S2:nn2opt | 10 | 0.33 | 127.254 |
| S2:held_karp | 10 | 5.47 | 122.613 |
| S3:input | 13 | 0.368 | 160.321 |
| S3:nn | 13 | 0.376 | 130.091 |
| S3:nn2opt | 13 | 0.418 | 123.229 |
| S3:held_karp | 13 | 69.034 | 118.903 |
| S4:input | 25 | 0.691 | 276.742 |
| S4:nn | 25 | 0.719 | 165.087 |
| S4:nn2opt | 25 | 0.831 | 155.742 |
| S5:input | 41 | 1.138 | 369.640 |
| S5:nn | 41 | 1.22 | 242.812 |
| S5:nn2opt | 41 | 1.531 | 193.175 |

