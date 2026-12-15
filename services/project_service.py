"""Integrasi seluruh komponen: proses masuk, keluar, antrean, undo, dan laporan."""
import math
from datetime import datetime

from structures.stack import AuditStack
from models.data_model import CATEGORIES, TARIF_PER_JAM, Vehicle, WaitingEntry, normalize_plate, rupiah
from structures.graph import ENTRY_NODE, EXIT_NODE, build_default_graph, zone_node
from structures.linked_list import ParkingHistory
from services.parking_lot import ParkingLot
from services.vehicle_registry import VehicleRegistry
from structures.queue import WaitingQueue


class ParkingService:
    def __init__(self, layout=None):
        self.lot = ParkingLot(layout)
        self.registry = VehicleRegistry()
        self.queue = WaitingQueue()
        self.history = ParkingHistory()
        self.audit = AuditStack()
        self.graph = build_default_graph(self.lot.zone_names)

    # ---------- helper ----------
    def _zone_order(self):
        """Zona terdekat dari gerbang masuk (berdasarkan graph) mendapat prioritas."""
        dist = self.graph.distances_from(ENTRY_NODE)
        return sorted(self.lot.zone_names,
                      key=lambda z: (dist.get(zone_node(z), math.inf), z))

    @staticmethod
    def calculate_fee(category, entry_time, exit_time):
        seconds = (exit_time - entry_time).total_seconds()
        if seconds < 0:
            raise ValueError("Waktu keluar tidak boleh lebih awal dari waktu masuk.")
        hours = max(1, math.ceil(seconds / 3600))
        return hours, hours * TARIF_PER_JAM[category]

    def _park(self, vehicle, slot, now, queue_entry=None):
        self.registry.register_entry(vehicle, slot.slot_id, now)
        self.lot.occupy(slot.slot_id, vehicle.plate)
        self.history.append({"type": "MASUK", "plate": vehicle.plate, "category": vehicle.category,
                             "slot": slot.slot_id, "time": now})
        self.audit.push({"type": "ENTRY", "plate": vehicle.plate, "slot_id": slot.slot_id,
                         "queue_entry": queue_entry})

    def _parked_result(self, vehicle, slot):
        route, distance = self.graph.show_route(ENTRY_NODE, zone_node(slot.zone))
        return {"status": "parked", "plate": vehicle.plate, "slot": slot.slot_id,
                "zone": slot.zone, "route": route, "distance": distance}

    def _process_queue(self, now):
        """Isi slot kosong dari antrean (FIFO per kategori)."""
        promoted = []
        for category in CATEGORIES:
            while True:
                slot = self.lot.find_available_slot(category, self._zone_order())
                if slot is None:
                    break
                entry = self.queue.dequeue_for(category)
                if entry is None:
                    break
                self._park(entry.vehicle, slot, now, queue_entry=entry)
                promoted.append(self._parked_result(entry.vehicle, slot))
        return promoted

    # ---------- operasi utama ----------
    def arrive(self, plate, category, now=None):
        now = now or datetime.now()
        vehicle = Vehicle(plate, category)
        if self.registry.is_active(vehicle.plate):
            raise ValueError(f"Kendaraan {vehicle.plate} masih tercatat aktif di area parkir.")
        if self.queue.contains(vehicle.plate):
            raise ValueError(f"Kendaraan {vehicle.plate} sudah berada dalam antrean.")
        slot = self.lot.find_available_slot(vehicle.category, self._zone_order())
        if slot is None:
            self.queue.enqueue(WaitingEntry(vehicle, now))
            self.audit.push({"type": "QUEUE", "plate": vehicle.plate})
            return {"status": "queued", "plate": vehicle.plate, "position": len(self.queue)}
        self._park(vehicle, slot, now)
        return self._parked_result(vehicle, slot)

    def depart(self, plate, now=None):
        now = now or datetime.now()
        plate = normalize_plate(plate)
        record = self.registry.get(plate)
        if record is None:
            raise ValueError(f"Kendaraan {plate} tidak memiliki catatan masuk aktif.")
        category = record["vehicle"].category
        hours, fee = self.calculate_fee(category, record["entry_time"], now)  # validasi dulu

        self.registry.register_exit(plate)
        slot = self.lot.release(record["slot_id"])
        self.history.append({"type": "KELUAR", "plate": plate, "category": category,
                             "slot": slot.slot_id, "time": now, "hours": hours, "fee": fee})
        self.audit.push({"type": "EXIT", "record": record, "slot_id": slot.slot_id})
        route, distance = self.graph.show_route(zone_node(slot.zone), EXIT_NODE)
        promoted = self._process_queue(now)
        return {"plate": plate, "slot": slot.slot_id, "entry_time": record["entry_time"],
                "exit_time": now, "hours": hours, "fee": fee,
                "route": route, "distance": distance, "promoted": promoted}

    def cancel_waiting(self, plate):
        """Kendaraan menyerah menunggu dan keluar dari antrean (dapat di-undo)."""
        plate = normalize_plate(plate)
        removed = self.queue.remove(plate)
        if removed is None:
            raise ValueError(f"Kendaraan {plate} tidak ada dalam antrean.")
        entry, index = removed
        self.audit.push({"type": "QUEUE_CANCEL", "entry": entry, "index": index})
        return {"plate": plate, "index": index + 1}

    def find_vehicle(self, plate, now=None):
        """Cari kendaraan: sedang parkir, sedang antre, atau tidak ditemukan."""
        now = now or datetime.now()
        plate = normalize_plate(plate)
        record = self.registry.get(plate)
        if record is not None:
            slot = self.lot.get_slot(record["slot_id"])
            category = record["vehicle"].category
            hours, fee = self.calculate_fee(category, record["entry_time"], max(now, record["entry_time"]))
            return {"status": "parked", "plate": plate, "category": category, "slot": slot.slot_id,
                    "zone": slot.zone, "entry_time": record["entry_time"],
                    "hours": hours, "estimated_fee": fee}
        for i, entry in enumerate(self.queue.items(), 1):
            if entry.vehicle.plate == plate:
                return {"status": "queued", "plate": plate, "category": entry.vehicle.category,
                        "position": i, "arrival_time": entry.arrival_time}
        return {"status": "none", "plate": plate}

    def zone_stats(self):
        """Statistik hunian per zona: list dict(zone, category, total, used, free, percent)."""
        stats = []
        for zone in self.lot.zone_names:
            slots = self.lot.slots_in_zone(zone)
            used = sum(1 for s in slots if not s.is_free)
            total = len(slots)
            stats.append({"zone": zone, "category": slots[0].category, "total": total, "used": used,
                          "free": total - used, "percent": round(100 * used / total) if total else 0})
        return stats

    def undo(self):
        """Batalkan aksi terakhir. Karena memakai stack, hanya aksi paling akhir
        (yang belum diikuti transaksi lanjutan) yang dapat dibatalkan."""
        action = self.audit.pop()
        if action is None:
            raise ValueError("Tidak ada aksi yang dapat dibatalkan.")
        kind = action["type"]
        if kind == "QUEUE":
            self.queue.remove_last()
            return {"type": kind, "message": f"Antrean {action['plate']} dibatalkan."}
        if kind == "QUEUE_CANCEL":
            entry = action["entry"]
            self.queue.insert(action["index"], entry)
            return {"type": kind,
                    "message": f"{entry.vehicle.plate} dikembalikan ke antrean posisi {action['index'] + 1}."}
        if kind == "ENTRY":
            self.registry.register_exit(action["plate"])
            self.lot.release(action["slot_id"])
            self.history.remove_last()
            if action["queue_entry"] is not None:
                self.queue.push_front(action["queue_entry"])
                msg = (f"Masuk {action['plate']} ke {action['slot_id']} dibatalkan; "
                       "kendaraan kembali ke depan antrean.")
            else:
                msg = f"Masuk {action['plate']} ke {action['slot_id']} dibatalkan."
            return {"type": kind, "message": msg}
        if kind == "EXIT":
            record = action["record"]
            self.history.remove_last()
            self.lot.occupy(action["slot_id"], record["vehicle"].plate)
            self.registry.restore(record)
            return {"type": kind,
                    "message": f"Keluar {record['vehicle'].plate} dibatalkan; slot {action['slot_id']} terisi kembali."}
        raise ValueError(f"Jenis aksi tidak dikenal: {kind}")

    # ---------- tampilan & laporan ----------
    def is_consistent(self):
        total, occupied, free = self.lot.counts()
        if occupied + free != total:
            return False
        lot_plates = {s.plate for s in self.lot.slots if not s.is_free}
        if len(lot_plates) != occupied:  # satu plat tidak boleh menempati dua slot
            return False
        if set(self.registry.active) != self.registry.active_plates:
            return False
        if lot_plates != self.registry.active_plates:
            return False
        for plate, rec in self.registry.active.items():
            if self.lot.get_slot(rec["slot_id"]).plate != plate:
                return False
        queued = [e.vehicle.plate for e in self.queue.items()]
        if len(queued) != len(set(queued)) or set(queued) & self.registry.active_plates:
            return False
        return True

    def report(self):
        total, occupied, free = self.lot.counts()
        records = self.history.to_list()
        masuk = sum(1 for r in records if r["type"] == "MASUK")
        keluar = sum(1 for r in records if r["type"] == "KELUAR")
        pendapatan = sum(r["fee"] for r in records if r["type"] == "KELUAR")
        lines = ["=== LAPORAN PARKIR ===",
                 f"Total slot       : {total}",
                 f"Slot terisi      : {occupied}",
                 f"Slot kosong      : {free}",
                 f"Kendaraan antre  : {len(self.queue)}",
                 f"Total masuk      : {masuk}",
                 f"Total keluar     : {keluar}",
                 f"Pendapatan       : {rupiah(pendapatan)}"]
        for st in self.zone_stats():
            bar = "#" * (st["percent"] // 10) + "." * (10 - st["percent"] // 10)
            lines.append(f"  Zona {st['zone']} ({st['category']}): {st['used']}/{st['total']} terisi "
                         f"[{bar}] {st['percent']}%")
        lines.append(f"Aksi tercatat di audit stack: {len(self.audit)}")
        lines.append("Konsistensi data : " + ("OK" if self.is_consistent() else "TIDAK KONSISTEN"))
        return "\n".join(lines)
