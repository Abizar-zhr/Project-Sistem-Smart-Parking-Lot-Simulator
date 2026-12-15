"""Anggota 1 - ParkingLot: slot & zona disimpan dalam Array List (list Python)."""
from models.data_model import CATEGORIES, Slot

# zona -> (kategori slot, jumlah slot). 3 zona, 14 slot.
DEFAULT_LAYOUT = {
    "A": ("mobil", 5),
    "B": ("motor", 5),
    "C": ("mobil", 4),
}


class ParkingLot:
    def __init__(self, layout=None):
        layout = layout or DEFAULT_LAYOUT
        self.slots = []  # Array List: seluruh slot parkir
        self._index = {}  # slot_id -> Slot, untuk akses cepat
        self.zone_names = list(layout)
        for zone, (category, count) in layout.items():
            if category not in CATEGORIES:
                raise ValueError(f"Kategori zona {zone} tidak valid: {category}")
            for i in range(1, count + 1):
                slot = Slot(f"{zone}{i:02d}", zone, category)
                self.slots.append(slot)
                self._index[slot.slot_id] = slot

    def get_slot(self, slot_id):
        if slot_id not in self._index:
            raise ValueError(f"Slot {slot_id} tidak ditemukan.")
        return self._index[slot_id]

    def slots_in_zone(self, zone):
        return [s for s in self.slots if s.zone == zone]

    def find_available_slot(self, category, zone_order=None):
        """Aturan: slot kosong dengan kategori sama, zona sesuai urutan prioritas, lalu nomor slot terkecil."""
        order = zone_order or self.zone_names
        rank = {zone: i for i, zone in enumerate(order)}
        candidates = [s for s in self.slots if s.is_free and s.category == category]
        if not candidates:
            return None
        return min(candidates, key=lambda s: (rank.get(s.zone, len(rank)), s.slot_id))

    def occupy(self, slot_id, plate):
        slot = self.get_slot(slot_id)
        if not slot.is_free:
            raise ValueError(f"Slot {slot_id} sudah terisi oleh {slot.plate}.")
        slot.plate = plate
        return slot

    def release(self, slot_id):
        slot = self.get_slot(slot_id)
        if slot.is_free:
            raise ValueError(f"Slot {slot_id} sudah kosong.")
        slot.plate = None
        return slot

    def counts(self):
        """Mengembalikan (total, terisi, kosong)."""
        total = len(self.slots)
        occupied = sum(1 for s in self.slots if not s.is_free)
        return total, occupied, total - occupied

    def show_slots(self):
        lines = ["=== DENAH AREA PARKIR ==="]
        for zone in self.zone_names:
            zone_slots = self.slots_in_zone(zone)
            used = sum(1 for s in zone_slots if not s.is_free)
            category = zone_slots[0].category if zone_slots else "-"
            lines.append(f"Zona {zone} ({category}) - terisi {used}/{len(zone_slots)}")
            cells = [f"[{s.slot_id}: {s.plate or 'kosong'}]" for s in zone_slots]
            lines.append("  " + " ".join(cells))
        total, occupied, free = self.counts()
        lines.append(f"Total: {total} slot | terisi {occupied} | kosong {free}")
        return "\n".join(lines)
