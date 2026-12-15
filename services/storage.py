"""Penyimpanan data: simpan/muat status ke JSON dan ekspor riwayat ke CSV.

Yang disimpan: kendaraan aktif, antrean, dan riwayat. Audit stack (undo) tidak disimpan,
sehingga undo hanya berlaku pada sesi program yang sedang berjalan.
"""
import csv
import json
import os
from datetime import datetime

from models.data_model import Vehicle, WaitingEntry

FORMAT_VERSION = 1


def _dt(value):
    return value.isoformat(timespec="seconds")


def snapshot(service):
    return {
        "version": FORMAT_VERSION,
        "active": [
            {"plate": r["vehicle"].plate, "category": r["vehicle"].category,
             "slot": r["slot_id"], "entry_time": _dt(r["entry_time"])}
            for r in service.registry.active.values()
        ],
        "queue": [
            {"plate": e.vehicle.plate, "category": e.vehicle.category, "arrival_time": _dt(e.arrival_time)}
            for e in service.queue.items()
        ],
        "history": [{**r, "time": _dt(r["time"])} for r in service.history.to_list()],
    }


def save_json(service, path):
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(snapshot(service), f, indent=2, ensure_ascii=False)
    os.replace(tmp, path)  # tulis atomik agar file lama tidak rusak jika terhenti


def load_json(service, path):
    """Muat data ke service yang masih kosong. Mengembalikan True jika file ada dan valid."""
    if not os.path.exists(path):
        return False
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if data.get("version") != FORMAT_VERSION:
        raise ValueError("Versi format file data tidak dikenal.")
    if service.registry.active or len(service.queue) or len(service.history):
        raise ValueError("Data hanya bisa dimuat ke sistem yang masih kosong.")

    for item in data["active"]:
        vehicle = Vehicle(item["plate"], item["category"])
        slot = service.lot.get_slot(item["slot"])  # ValueError jika slot tidak ada di layout
        service.lot.occupy(slot.slot_id, vehicle.plate)
        service.registry.register_entry(vehicle, slot.slot_id, datetime.fromisoformat(item["entry_time"]))
    for item in data["queue"]:
        service.queue.enqueue(WaitingEntry(Vehicle(item["plate"], item["category"]),
                                           datetime.fromisoformat(item["arrival_time"])))
    for rec in data["history"]:
        rec = dict(rec)
        rec["time"] = datetime.fromisoformat(rec["time"])
        service.history.append(rec)
    if not service.is_consistent():
        raise ValueError("Data yang dimuat tidak konsisten.")
    return True


def export_history_csv(service, path):
    """Tulis seluruh riwayat (urutan lama ke baru) ke CSV. Mengembalikan jumlah baris."""
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    records = service.history.to_list()
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["waktu", "jenis", "plat", "kategori", "slot", "lama_jam", "biaya"])
        for r in records:
            writer.writerow([r["time"].strftime("%Y-%m-%d %H:%M"), r["type"], r["plate"], r["category"],
                             r["slot"], r.get("hours", ""), r.get("fee", "")])
    return len(records)
