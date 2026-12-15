# Panduan Tahap demi Tahap (3 Anggota)

Kode sudah lengkap dan dapat dijalankan. Dokumen ini membantu tiap anggota memahami bagiannya, mengecek hasilnya, dan menjelaskannya saat demonstrasi. Panduan mewajibkan **seluruh anggota** ikut presentasi, jadi tiap anggota harus bisa menjelaskan bagiannya sendiri dan alur integrasinya.

## Tahap 0 - Persiapan bersama

1. Pasang Python 3.8+ (`python --version`).
2. Ekstrak zip, buka terminal di folder `mini_project/`.
3. Jalankan `python -m unittest discover -v` dan pastikan semua test **OK**.
4. Jalankan `python main.py`, pilih **13** (demo skenario) untuk melihat alur utuh.
5. Baca `docs/rancangan_struktur_data.md` bersama-sama.

## Anggota 1 - Slot, zona, kendaraan, Array List, Dictionary, Set

| Tahap | Kerjakan / pelajari | File |
|---|---|---|
| 1 | Pahami `Vehicle`, `Slot`, `normalize_plate` (plat dirapikan: huruf besar, tanpa spasi, hanya huruf/angka) | `models/data_model.py` |
| 2 | Pahami layout zona (`DEFAULT_LAYOUT`) dan pembuatan slot A01, A02, ... ke dalam **list** | `services/parking_lot.py` |
| 3 | Pahami `find_available_slot`: kategori sama, zona terdekat, nomor terkecil | `services/parking_lot.py` |
| 4 | Pahami `show_slots`, `occupy`, `release`, `counts` | `services/parking_lot.py` |
| 5 | Pahami `VehicleRegistry`: **Dictionary** `active` (plat -> detail) dan **Set** `active_plates` (cegah ganda) | `services/vehicle_registry.py` |
| 6 | Coba: menu 1, menu 2 (plat sama dua kali), menu 9 (cari kendaraan) | `main.py` |

Yang perlu bisa dijelaskan: mengapa list untuk slot, mengapa dictionary dan set dipakai bersamaan (dictionary menyimpan detail, set menjamin keunikan dan cek cepat), dan bagaimana plat ganda ditolak.

## Anggota 2 - Queue, Doubly Linked List, proses masuk-keluar

| Tahap | Kerjakan / pelajari | File |
|---|---|---|
| 1 | Pahami `Node` (single) dan `HistoryNode` (doubly: `prev`, `next`) | `models/node.py` |
| 2 | Pahami `Queue`: `enqueue`, `dequeue`, `front`, `rear` dengan `head` dan `tail` | `structures/queue.py` |
| 3 | Pahami `WaitingQueue`: `dequeue_for` (FIFO per kategori), `remove`, `insert` | `structures/queue.py` |
| 4 | Pahami `ParkingHistory`: `append`, `previous`, `next`, `remove_last` | `structures/linked_list.py` |
| 5 | Ikuti alur `arrive()` dan `depart()`: validasi, cari slot, antre, tarif, panggil antrean | `services/project_service.py` |
| 6 | Coba: isi 9 mobil lalu mobil ke-10 (antre); menu 3 mengeluarkan satu mobil; menu 5 untuk navigasi riwayat | `main.py` |

Yang perlu bisa dijelaskan: mengapa Queue (FIFO), mengapa doubly linked list (maju dan mundur), langkah saat kendaraan keluar sampai antrean diproses, dan cara tarif dihitung.

## Anggota 3 - Graph, Stack undo/audit, integrasi laporan

| Tahap | Kerjakan / pelajari | File |
|---|---|---|
| 1 | Pahami `Stack`: `push`, `pop`, `peek` dengan penunjuk `top` | `structures/stack.py` |
| 2 | Pahami `ParkingGraph`: adjacency list, `add_zone`, `add_path` | `structures/graph.py` |
| 3 | Pahami `show_route` (Dijkstra), `bfs` (memakai Queue), `dfs` (memakai Stack) | `structures/graph.py` |
| 4 | Pahami `undo()` untuk aksi ENTRY, EXIT, QUEUE, QUEUE_CANCEL dan batasannya | `services/project_service.py` |
| 5 | Pahami `report()`, `zone_stats()`, `is_consistent()` | `services/project_service.py` |
| 6 | Pahami penyimpanan JSON dan ekspor CSV | `services/storage.py` |
| 7 | Coba: menu 6 (rute), menu 12 (BFS/DFS), menu 7 (undo), menu 8 (laporan) | `main.py` |

Yang perlu bisa dijelaskan: graph beserta bobotnya, perbedaan BFS dan DFS pada graph parkir, mengapa undo bersifat LIFO dan batasannya, serta apa saja yang dicek `is_consistent()`.

## Tahap akhir bersama - Pengujian, dokumen, presentasi

1. **Pengujian:** jalankan `python -m unittest discover -v`. Lima skenario minimal dari panduan ada di `tests/test_parking.py`; bukti input-output ada di `docs/bukti_pengujian.md`. Bila ingin bukti berupa tangkapan layar, jalankan skenario di menu program lalu ambil screenshot.
2. **Dokumen:** `docs/rancangan_struktur_data.md` (versi Word: `docs/Rancangan_dan_Bukti_Pengujian.docx`) sudah memuat alasan pemilihan, operasi, dan diagram. Tambahkan nama kelompok dan anggota di halaman depan.
3. **README:** sudah berisi deskripsi, cara menjalankan, menu, dan contoh penggunaan.
4. **Presentasi** (saran urutan, tiap anggota 3-4 menit): pembukaan kasus dan alur (Anggota 1) -> Queue, riwayat, proses keluar-masuk (Anggota 2) -> Graph, undo, laporan (Anggota 3) -> demo langsung bersama, mulai dari menu 13 lalu coba satu kondisi tepi (plat ganda).
5. **Latihan tanya jawab:** siapkan jawaban untuk "kenapa struktur ini dipilih", "apa kompleksitas operasinya", dan "apa yang terjadi bila ... (plat ganda, keluar tanpa masuk, antrean penuh)".

## Skenario demo yang disarankan

1. Menu 1: denah kosong.
2. Menu 2: masuk `B123` (mobil), dapat A01; masuk `B124`, dapat A02.
3. Menu 2: masuk `B123` lagi, ditolak.
4. Menu 13: demo lengkap termasuk antrean dan undo.
5. Menu 3: keluar `B123` lama parkir `2`, biaya Rp10.000, A01 kosong lagi.
6. Menu 5: telusuri riwayat dengan `p` dan `n`.
7. Menu 6 dan 12: rute dan keterhubungan graph.
8. Menu 8: laporan dengan baris "Konsistensi data: OK".
