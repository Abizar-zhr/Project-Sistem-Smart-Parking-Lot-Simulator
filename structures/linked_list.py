"""Anggota 2 - ParkingHistory: Doubly Linked List untuk riwayat masuk-keluar."""
from models.node import HistoryNode


class ParkingHistory:
    def __init__(self):
        self.head = None
        self.tail = None
        self.current = None  # kursor navigasi
        self._size = 0

    def __len__(self):
        return self._size

    def append(self, record):
        node = HistoryNode(record)
        if self.tail is None:
            self.head = self.tail = node
        else:
            node.prev = self.tail
            self.tail.next = node
            self.tail = node
        self.current = node
        self._size += 1

    def remove_last(self):
        """Hapus catatan terakhir (dipakai undo)."""
        if self.tail is None:
            return None
        node = self.tail
        self.tail = node.prev
        if self.tail is None:
            self.head = None
        else:
            self.tail.next = None
        self.current = self.tail
        self._size -= 1
        return node.record

    def current_record(self):
        return self.current.record if self.current else None

    def previous(self):
        """Pindah ke catatan sebelumnya. Mengembalikan None jika sudah di awal."""
        if self.current is None or self.current.prev is None:
            return None
        self.current = self.current.prev
        return self.current.record

    def next(self):
        """Pindah ke catatan berikutnya. Mengembalikan None jika sudah di akhir."""
        if self.current is None or self.current.next is None:
            return None
        self.current = self.current.next
        return self.current.record

    def position(self):
        """Nomor urut catatan pada kursor (mulai dari 1), 0 jika kosong."""
        pos, node = 0, self.head
        while node is not None:
            pos += 1
            if node is self.current:
                return pos
            node = node.next
        return 0

    def to_list(self, reverse=False):
        out = []
        node = self.tail if reverse else self.head
        while node is not None:
            out.append(node.record)
            node = node.prev if reverse else node.next
        return out
