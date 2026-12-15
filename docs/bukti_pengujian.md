# Bukti Pengujian - Smart Parking Lot Simulator

Seluruh output di bawah dihasilkan dengan menjalankan program (`ParkingService`) secara nyata; waktu dibuat tetap (simulasi) agar hasilnya dapat diulang. Pengujian otomatis lengkap ada di folder `tests/` (`python -m unittest discover -v`).

## A. Skenario normal dan skenario pengujian minimal

### A1. Contoh skenario panduan (Zona A: A01, A02)

| Input | Output program |
|---|---|
| Masuk B123 (mobil) | B123 menempati slot A01 (Zona A) |
| Masuk B124 (mobil) | B124 menempati slot A02 (Zona A) |
| Keluar B123 setelah 1 jam | B123 keluar dari A01, 1 jam, Rp5.000 |
| Status slot A01 setelah B123 keluar | kosong |
| Masuk B125 (mobil) | B125 menempati slot A01 (Zona A) |

**Hasil: LULUS**

### A2. Plat nomor aktif tidak boleh masuk dua kali

| Input | Output program |
|---|---|
| Masuk B123 (mobil) | B123 menempati slot A01 (Zona A) |
| Masuk lagi 'b 123' (plat sama, huruf kecil + spasi) | Gagal: Kendaraan B123 masih tercatat aktif di area parkir. |

**Hasil: LULUS**

### A3. Slot yang terisi tidak dapat diberikan kepada kendaraan lain

| Input | Output program |
|---|---|
| Masuk B1 (mobil) | B1 menempati slot A01 (Zona A) |
| Masuk B2 (mobil), slot mobil sudah penuh | B2 masuk antrean posisi 1 |
| Paksa isi A01 untuk B2 | Gagal: Slot A01 sudah terisi oleh B1. |

**Hasil: LULUS**

### A4. Kendaraan keluar harus memiliki catatan masuk aktif

| Input | Output program |
|---|---|
| Keluar B999 (belum pernah masuk) | Gagal: Kendaraan B999 tidak memiliki catatan masuk aktif. |
| Masuk B1 (mobil) | B1 menempati slot A01 (Zona A) |
| Keluar B1 setelah 1 jam | B1 keluar dari A01, 1 jam, Rp5.000 |
| Keluar B1 untuk kedua kalinya | Gagal: Kendaraan B1 tidak memiliki catatan masuk aktif. |

**Hasil: LULUS**

### A5. Antrean diproses sesuai FIFO

| Input | Output program |
|---|---|
| Masuk X1 (mobil) | X1 menempati slot A01 (Zona A) |
| Masuk Q1 (mobil) | Q1 masuk antrean posisi 1 |
| Masuk Q2 (mobil) | Q2 masuk antrean posisi 2 |
| Masuk Q3 (mobil) | Q3 masuk antrean posisi 3 |
| Keluar X1 setelah 1 jam | X1 keluar dari A01, 1 jam, Rp5.000; Q1 dari antrean menempati A01 |
| Keluar Q1 setelah 1 jam | Q1 keluar dari A01, 1 jam, Rp5.000; Q2 dari antrean menempati A01 |
| Keluar Q2 setelah 1 jam | Q2 keluar dari A01, 1 jam, Rp5.000; Q3 dari antrean menempati A01 |

**Hasil: LULUS**

### A6. Jumlah slot kosong dan terisi selalu konsisten

| Input | Output program |
|---|---|
| Masuk B1 mobil | B1 menempati slot A01 (Zona A) | total 14, terisi 1, kosong 13, konsisten: ya |
| Masuk D1 motor | D1 menempati slot B01 (Zona B) | total 14, terisi 2, kosong 12, konsisten: ya |
| Masuk B2 mobil | B2 menempati slot A02 (Zona A) | total 14, terisi 3, kosong 11, konsisten: ya |
| Keluar B1 setelah 2 jam | B1 keluar dari A01, 2 jam, Rp10.000 | total 14, terisi 2, kosong 12, konsisten: ya |
| Undo | Keluar B1 dibatalkan; slot A01 terisi kembali. | total 14, terisi 3, kosong 11, konsisten: ya |

**Hasil: LULUS**

### A7. Undo berurutan (stack) dan dibatasi transaksi lanjutan

| Input | Output program |
|---|---|
| Masuk B1 | B1 menempati slot A01 (Zona A) |
| Masuk B2 (antre) | B2 masuk antrean posisi 1 |
| Keluar B1 (B2 otomatis masuk) | B1 keluar dari A01, 1 jam, Rp5.000; B2 dari antrean menempati A01 |
| Undo 1 | Masuk B2 ke A01 dibatalkan; kendaraan kembali ke depan antrean. |
| Undo 2 | Keluar B1 dibatalkan; slot A01 terisi kembali. |

**Hasil: LULUS**

### A8. Perhitungan tarif (dibulatkan ke atas, minimal 1 jam)

| Input | Output program |
|---|---|
| Mobil parkir 2,5 jam | B1 keluar dari A01, 3 jam, Rp15.000 |
| Motor parkir 5 menit | D1 keluar dari B01, 1 jam, Rp2.000 |

**Hasil: LULUS**

## B. Kondisi tepi dan input tidak valid

| Kondisi | Output program |
|---|---|
| Plat kosong | Gagal: Plat nomor tidak boleh kosong. |
| Plat berisi simbol 'B-12#' | Gagal: Plat nomor hanya boleh berisi huruf dan angka. |
| Kategori 'truk' | Gagal: Kategori harus salah satu dari: mobil, motor. |
| Undo saat belum ada aksi | Gagal: Tidak ada aksi yang dapat dibatalkan. |
| Riwayat kosong, previous() | None (tidak ada catatan) |
| Batalkan antrean plat yang tidak ada | Gagal: Kendaraan ZZ9 tidak ada dalam antrean. |
| Keluar dengan waktu lebih awal dari waktu masuk | Gagal: Waktu keluar tidak boleh lebih awal dari waktu masuk. |
| Slot A01 setelah keluar gagal | tetap terisi oleh B1 |
| Rute ke zona yang tidak ada | Gagal: Node 'Zona Z' tidak ada di graph. |
| Cari plat yang tidak ada | none |

**Hasil: LULUS**

## C. Rute dan keterhubungan graph

| Operasi | Output |
|---|---|
| Rute terpendek Gerbang Masuk ke Zona C | Gerbang Masuk -> Zona A -> Zona B -> Zona C (40 m) |
| Rute terpendek Zona C ke Gerbang Keluar | Zona C -> Gerbang Keluar (10 m) |
| BFS dari Gerbang Masuk | Gerbang Masuk -> Zona A -> Zona B -> Gerbang Keluar -> Zona C |
| DFS dari Gerbang Masuk | Gerbang Masuk -> Zona A -> Zona B -> Zona C -> Gerbang Keluar |

**Hasil: LULUS**

## Ringkasan

| No | Skenario | Hasil |
|---|---|---|
| A1 | Contoh skenario panduan (Zona A: A01, A02) | LULUS |
| A2 | Plat nomor aktif tidak boleh masuk dua kali | LULUS |
| A3 | Slot yang terisi tidak dapat diberikan kepada kendaraan lain | LULUS |
| A4 | Kendaraan keluar harus memiliki catatan masuk aktif | LULUS |
| A5 | Antrean diproses sesuai FIFO | LULUS |
| A6 | Jumlah slot kosong dan terisi selalu konsisten | LULUS |
| A7 | Undo berurutan (stack) dan dibatasi transaksi lanjutan | LULUS |
| A8 | Perhitungan tarif (dibulatkan ke atas, minimal 1 jam) | LULUS |
| B | Kondisi tepi dan input tidak valid | LULUS |
| C | Rute dan keterhubungan graph | LULUS |
