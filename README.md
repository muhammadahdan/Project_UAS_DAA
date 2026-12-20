# Project UAS DAA – Optimasi Rute Kurir Last-Mile Jakarta

UAS **INF203 – Desain dan Analisis Algoritma**.
Dijkstra, Held-Karp, dan Nearest Neighbor + 2-opt untuk menyusun urutan pengantaran kurir dengan jarak terpendek. Seluruh algoritma ditulis sendiri dengan Python.

## Anggota
- Muhammad Ahdanierrofie Ikhsan (2025071008)
- Muhammad Lutfi Hidayat (2025071009)

## Mulai dari sini
Seluruh proyek ada di folder **[`rute-kurir-jakarta/`](rute-kurir-jakarta/)**.

| Yang dicari | Lokasi |
|---|---|
| Penjelasan lengkap, cara menjalankan, struktur file | [`rute-kurir-jakarta/README.md`](rute-kurir-jakarta/README.md) |
| Kode algoritma | [`rute-kurir-jakarta/rute/`](rute-kurir-jakarta/rute/) |
| Pengujian | [`rute-kurir-jakarta/tests/`](rute-kurir-jakarta/tests/) |
| Benchmark dan hasil eksperimen | [`rute-kurir-jakarta/outputs/`](rute-kurir-jakarta/outputs/) |
| Dokumen D01–D13 (laporan, slide, naskah) | [`rute-kurir-jakarta/docs/`](rute-kurir-jakarta/docs/) |

## Menjalankan
```bash
git clone https://github.com/muhammadahdan/Project_UAS_DAA
cd Project_UAS_DAA/rute-kurir-jakarta
python -m venv .venv && .venv\Scripts\activate     # Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q
python -m rute.cli --scenario S2 --method auto
```
