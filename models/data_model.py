"""Model data dasar: Vehicle, Slot, WaitingEntry, konstanta, dan helper umum."""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

CATEGORIES = ("mobil", "motor")
TARIF_PER_JAM = {"mobil": 5000, "motor": 2000}  # tarif sederhana per jam (dibulatkan ke atas)


def normalize_plate(plate):
    """Rapikan plat nomor: hapus spasi, huruf kapital, validasi karakter."""
    cleaned = "".join(str(plate).split()).upper()
    if not cleaned:
        raise ValueError("Plat nomor tidak boleh kosong.")
    if not cleaned.isalnum():
        raise ValueError("Plat nomor hanya boleh berisi huruf dan angka.")
    return cleaned


def rupiah(amount):
    return "Rp" + f"{amount:,}".replace(",", ".")


@dataclass
class Vehicle:
    plate: str
    category: str

    def __post_init__(self):
        self.plate = normalize_plate(self.plate)
        self.category = str(self.category).strip().lower()
        if self.category not in CATEGORIES:
            raise ValueError(f"Kategori harus salah satu dari: {', '.join(CATEGORIES)}.")


@dataclass
class Slot:
    slot_id: str
    zone: str
    category: str
    plate: Optional[str] = None

    @property
    def is_free(self):
        return self.plate is None


@dataclass
class WaitingEntry:
    vehicle: Vehicle
    arrival_time: datetime
