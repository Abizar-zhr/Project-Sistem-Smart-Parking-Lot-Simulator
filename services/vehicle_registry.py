"""Anggota 1 - VehicleRegistry: Dictionary (detail kendaraan aktif) + Set (plat aktif)."""


class VehicleRegistry:
    def __init__(self):
        self.active = {}  # Dictionary: plat -> {"vehicle", "slot_id", "entry_time"}
        self.active_plates = set()  # Set: mencegah plat aktif terdaftar dua kali

    def is_active(self, plate):
        return plate in self.active_plates

    def get(self, plate):
        return self.active.get(plate)

    def register_entry(self, vehicle, slot_id, entry_time):
        if vehicle.plate in self.active_plates:
            raise ValueError(f"Kendaraan {vehicle.plate} sudah tercatat aktif di area parkir.")
        record = {"vehicle": vehicle, "slot_id": slot_id, "entry_time": entry_time}
        self.active[vehicle.plate] = record
        self.active_plates.add(vehicle.plate)
        return record

    def register_exit(self, plate):
        if plate not in self.active_plates:
            raise ValueError(f"Kendaraan {plate} tidak memiliki catatan masuk aktif.")
        self.active_plates.discard(plate)
        return self.active.pop(plate)

    def restore(self, record):
        """Dipakai oleh undo untuk mengembalikan catatan aktif yang sempat dihapus."""
        plate = record["vehicle"].plate
        if plate in self.active_plates:
            raise ValueError(f"Kendaraan {plate} sudah aktif.")
        self.active[plate] = record
        self.active_plates.add(plate)
