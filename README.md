# Smart Parking Lot Simulator

Mini Project Praktikum Struktur Data: simulasi sistem area parkir (3 zona, 14 slot) berbasis Python CLI untuk petugas parkir. Hanya memakai library standar Python 3.8+; Linked List, Stack, Queue, dan Graph diimplementasikan sendiri.

## Menjalankan

```
python main.py                  # menu interaktif
python -m unittest discover -v  # menjalankan pengujian
```

Jalankan dari dalam folder `mini_project/`.

## Struktur folder

```
mini_project/
├── main.py                       # CLI petugas parkir + demo skenario
├── models/
│   ├── data_model.py             # Vehicle, Slot, WaitingEntry, tarif, helper plat
│   └── node.py                   # Node (single) dan HistoryNode (doubly)
├── structures/
│   ├── linked_list.py            # ParkingHistory (Doubly Linked List)
│   ├── stack.py                  # Stack + AuditStack
│   ├── queue.py                  # Queue + WaitingQueue
│   └── graph.py                  # ParkingGraph (adjacency list, rute, BFS, DFS)
├── services/
│   ├── parking_lot.py            # ParkingLot (Array List slot dan zona)
│   ├── vehicle_registry.py       # VehicleRegistry (Dictionary + Set)
│   ├── project_service.py        # ParkingService: masuk, keluar, antrean, undo, laporan
│   └── storage.py                # simpan/muat JSON, ekspor riwayat CSV (opsional)
├── tests/                        # unit test (36 test)
├── docs/                         # rancangan struktur data, bukti pengujian, panduan tahapan, diagram
└── README.md
```

`tree.py` tidak dibuat karena proyek ini tidak membutuhkan Tree (panduan: struktur data tidak perlu dipaksakan ke semua kasus).

## Menu

| No | Fungsi |
|---|---|
| 1 | Denah dan status slot |
| 2 / 3 | Kendaraan masuk / keluar (menu 3 menerima lama parkir simulasi dalam jam) |
| 4 | Antrean menunggu |
| 5 | Riwayat masuk-keluar: `p` sebelumnya, `n` berikutnya, `l` semua, `q` kembali |
| 6 | Rute terpendek antar-zona |
| 7 | Undo aksi terakhir |
| 8 | Laporan dengan okupansi per zona |
| 9 | Cari kendaraan (parkir / antre / tidak ada) beserta estimasi biaya |
| 10 | Batalkan kendaraan dari antrean |
| 11 | Ekspor riwayat ke `data/riwayat_parkir.csv` |
| 12 | Keterhubungan area (BFS dan DFS) |
| 13 | Demo skenario (tidak mengubah data tersimpan) |
| 0 | Simpan dan keluar |

Pada setiap isian, ketik `0` atau `batal` untuk kembali ke menu. Setelah setiap aksi, tekan Enter untuk kembali ke menu. Data tersimpan otomatis ke `data/parking_data.json` dan dimuat lagi saat program dibuka (hapus folder `data/` untuk mulai dari kosong).

## Contoh penggunaan

```
Pilih menu: 2
Plat nomor            : B123
Kategori (mobil/motor): mobil
-> B123 menempati slot A01 (Zona A).
   Rute: Gerbang Masuk -> Zona A (10 m)

Pilih menu: 3
Plat nomor : B123
Lama parkir simulasi (jam, Enter = waktu nyata): 2
-> B123 keluar dari slot A01. Lama parkir 2 jam, biaya Rp10.000.
   Rute keluar: Zona A -> Gerbang Keluar (30 m)
```

## Struktur data

| Struktur data | Penerapan |
|---|---|
| Array List | `ParkingLot.slots`: daftar seluruh slot |
| Dictionary | `VehicleRegistry.active`: plat -> kendaraan, slot, waktu masuk |
| Set | `VehicleRegistry.active_plates`: mencegah plat aktif ganda |
| Doubly Linked List | `ParkingHistory`: riwayat dengan `previous()` / `next()` |
| Queue | `WaitingQueue`: antrean kendaraan menunggu slot (FIFO) |
| Stack | `AuditStack`: aksi terakhir untuk undo dan audit |
| Graph | `ParkingGraph`: gerbang masuk, zona, gerbang keluar |

Alasan pemilihan, operasi, dan kompleksitas ada di `docs/rancangan_struktur_data.md`.

## Aturan sistem

- Zona A: 5 slot mobil, Zona B: 5 slot motor, Zona C: 4 slot mobil.
- Slot dipilih berdasarkan kategori, zona terdekat dari gerbang masuk (jarak pada graph), lalu nomor slot terkecil.
- Jika tidak ada slot sesuai, kendaraan masuk antrean; saat slot kosong, antrean diproses FIFO per kategori.
- Tarif: mobil Rp5.000/jam, motor Rp2.000/jam, dibulatkan ke atas, minimal 1 jam.
- Undo hanya untuk aksi paling akhir di stack (belum ada transaksi lanjutan) dan tidak disimpan antar-sesi.

## Pembagian tugas

| Anggota | Tanggung jawab | File |
|---|---|---|
| 1 | Slot, zona, kendaraan, Array List, Dictionary, Set | `models/data_model.py`, `services/parking_lot.py`, `services/vehicle_registry.py` |
| 2 | Queue, Doubly Linked List, proses masuk-keluar | `structures/queue.py`, `structures/linked_list.py`, `models/node.py`, `arrive`/`depart` di `services/project_service.py` |
| 3 | Graph, Stack audit/undo, integrasi laporan | `structures/graph.py`, `structures/stack.py`, `undo`/`report` di `services/project_service.py`, `services/storage.py` |

Langkah kerja per anggota ada di `docs/PANDUAN_TAHAPAN.md`.
# Project-Sistem-Smart-Parking-Lot-Simulator
