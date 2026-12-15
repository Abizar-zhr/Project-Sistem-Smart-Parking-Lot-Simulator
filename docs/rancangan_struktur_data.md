---
title: "Rancangan Struktur Data - Smart Parking Lot Simulator"
subtitle: "Mini Project Praktikum Struktur Data (Python CLI)"
---

# 1. Ringkasan

Program menyimulasikan area parkir dengan 3 zona dan 14 slot (Zona A: 5 slot mobil, Zona B: 5 slot motor, Zona C: 4 slot mobil). Kendaraan masuk berdasarkan plat nomor, memperoleh slot sesuai kategori, masuk antrean bila slot penuh, lalu keluar sehingga slot tersedia kembali dan kendaraan berikutnya diproses dari antrean. Jalur internal area parkir dimodelkan sebagai graph.

Struktur data yang dinilai (Linked List, Stack, Queue, Graph) diimplementasikan sendiri dengan class `Node`; tidak memakai `collections.deque`, `heapq`, atau library graph. List, Dictionary, dan Set bawaan Python dipakai untuk representasi data dasar sesuai materi.

# 2. Alur program

![Alur masuk, antre, dan keluar](img/alur.png){width=75%}

# 3. Pemilihan struktur data

| Struktur data | Penerapan | Alasan pemilihan | File |
|---|---|---|---|
| Array List | `ParkingLot.slots`: daftar seluruh slot (A01, A02, ...) | Mudah ditelusuri untuk memeriksa slot kosong per kategori dan zona | `services/parking_lot.py` |
| Dictionary | `VehicleRegistry.active`: plat -> kendaraan, slot, waktu masuk | Pencarian kendaraan aktif langsung berdasarkan kunci (plat) | `services/vehicle_registry.py` |
| Set | `VehicleRegistry.active_plates`: plat yang sedang di area parkir | Menjamin plat aktif tidak terdaftar dua kali; cek keanggotaan cepat | `services/vehicle_registry.py` |
| Doubly Linked List | `ParkingHistory`: riwayat masuk-keluar | Setiap node punya `prev` dan `next`, sehingga navigasi catatan sebelumnya/berikutnya dua arah | `structures/linked_list.py`, `models/node.py` |
| Queue | `WaitingQueue`: kendaraan menunggu slot | FIFO: kendaraan yang lebih dulu datang dilayani lebih dulu | `structures/queue.py` |
| Stack | `AuditStack`: aksi terakhir (masuk, keluar, antre, batal antre) | LIFO: aksi terbaru dibatalkan lebih dulu; undo hanya untuk aksi yang belum diikuti transaksi lanjutan | `structures/stack.py` |
| Graph | `ParkingGraph`: gerbang masuk, zona, gerbang keluar | Memodelkan keterhubungan area dan jarak jalur untuk rute dan pemilihan zona terdekat | `structures/graph.py` |

# 4. Rancangan tiap struktur data

## 4.1 Array List dan Dictionary dan Set (Anggota 1)

- `Slot(slot_id, zone, category, plate)` disimpan dalam list `ParkingLot.slots`; slot kosong jika `plate` bernilai `None`.
- `find_available_slot(category)` menelusuri list, memilih slot kosong dengan kategori sama, lalu zona terdekat dari gerbang masuk (jarak pada graph), lalu nomor slot terkecil.
- `register_entry` menolak plat yang sudah ada di Set; bila lolos, data masuk ke Dictionary dan Set. `register_exit` menolak plat yang tidak ada di Set.
- Operasi lain: `show_slots`, `occupy`, `release`, `counts`, `get_slot`.

## 4.2 Queue (Anggota 2)

Single linked list dengan penunjuk `head` (front) dan `tail` (rear).

| Operasi | Fungsi | Kompleksitas |
|---|---|---|
| `enqueue(x)` | tambah di belakang | O(1) |
| `dequeue()` | ambil dari depan | O(1) |
| `front()`, `rear()`, `is_empty()` | melihat ujung antrean | O(1) |
| `dequeue_for(kategori)` | ambil kendaraan paling awal yang cocok dengan slot kosong | O(n) |
| `remove(plat)`, `insert(i, x)` | batal antre dan pemulihan lewat undo | O(n) |

Antrean diproses FIFO per kategori: saat slot mobil kosong, mobil terdepan di antrean diprioritaskan tanpa terhalang motor yang menunggu.

## 4.3 Doubly Linked List (Anggota 2)

Node `HistoryNode(record, prev, next)`, penunjuk `head`, `tail`, dan kursor `current`.

| Operasi | Fungsi |
|---|---|
| `append(record)` | tambah catatan di akhir (O(1)) |
| `previous()`, `next()` | pindah kursor ke catatan sebelumnya/berikutnya (O(1)); `None` bila di ujung |
| `remove_last()` | hapus catatan terakhir saat undo (O(1)) |
| `to_list(reverse)` | traversal maju atau mundur |
| `position()` | nomor catatan pada kursor |

## 4.4 Stack (Anggota 3)

Single linked list dengan penunjuk `top`. Operasi `push`, `pop`, `peek`, `is_empty`, `items`, semuanya O(1) kecuali `items` (O(n)).

Isi stack: `ENTRY`, `EXIT`, `QUEUE`, `QUEUE_CANCEL`. `ParkingService.undo()` mengambil aksi teratas lalu membalikkan efeknya (slot, registry, riwayat, antrean). Karena LIFO, keluarnya kendaraan yang memicu kendaraan antrean masuk baru dapat dibatalkan setelah masuknya kendaraan antrean itu dibatalkan lebih dulu; inilah pembatasan "belum menimbulkan transaksi lanjutan".

## 4.5 Graph (Anggota 3)

![Graph jalur area parkir (berarah, berbobot)](img/graph.png){width=100%}

Representasi adjacency list: `{node: {tetangga: jarak}}`.

| Operasi | Fungsi | Kompleksitas |
|---|---|---|
| `add_zone(nama)`, `add_path(a, b, jarak, dua_arah)` | membangun graph | O(1) |
| `show_route(a, b)` | rute dan jarak terpendek (Dijkstra sederhana, tanpa heapq) | O(V^2) |
| `bfs(mulai)` | kunjungan melebar, memakai Queue | O(V + E) |
| `dfs(mulai)` | kunjungan mendalam, memakai Stack | O(V + E) |
| `reachable(a, b)` | cek keterjangkauan | O(V + E) |

Jarak dari gerbang masuk dipakai untuk menentukan zona yang dipilih lebih dulu (Zona A 10 m, B 25 m, C 40 m).

# 5. Aturan dan batasan

- Kategori kendaraan: mobil dan motor; slot hanya diberikan pada kategori yang sama.
- Tarif: mobil Rp5.000/jam, motor Rp2.000/jam, dibulatkan ke atas, minimal 1 jam; tanpa pembayaran digital.
- Konsistensi: jumlah slot terisi + kosong = total; Set plat aktif = kunci Dictionary = plat pada slot terisi; plat antre tidak boleh sekaligus aktif.
- Penyimpanan ke JSON dan ekspor CSV bersifat opsional (pengembangan); undo tidak ikut disimpan.
