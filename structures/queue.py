"""Queue (FIFO) berbasis single linked list dengan head (front) dan tail (rear), diimplementasikan sendiri.

Queue        : struktur generik (enqueue, dequeue, front, rear, is_empty, size).
WaitingQueue : Queue kendaraan menunggu slot, dengan operasi khusus kasus parkir.
"""
from models.node import Node


class Queue:
    def __init__(self):
        self._head = None  # front: elemen yang paling dulu masuk
        self._tail = None  # rear : elemen yang paling akhir masuk
        self._size = 0

    def __len__(self):
        return self._size

    def is_empty(self):
        return self._head is None

    def enqueue(self, data):
        node = Node(data)
        if self._tail is None:
            self._head = self._tail = node
        else:
            self._tail.next = node
            self._tail = node
        self._size += 1

    def dequeue(self):
        """FIFO murni: ambil elemen terdepan; None jika kosong."""
        if self._head is None:
            return None
        node = self._head
        self._head = node.next
        if self._head is None:
            self._tail = None
        self._size -= 1
        return node.data

    def front(self):
        return self._head.data if self._head else None

    def rear(self):
        return self._tail.data if self._tail else None

    def items(self):
        """Isi antrean dari depan ke belakang."""
        out, node = [], self._head
        while node is not None:
            out.append(node.data)
            node = node.next
        return out

    def insert_at(self, index, data):
        """Sisipkan pada indeks tertentu (0 = paling depan)."""
        if index < 0 or index > self._size:
            raise IndexError("Indeks di luar jangkauan antrean.")
        if index == 0:
            node = Node(data, self._head)
            self._head = node
            if self._tail is None:
                self._tail = node
        elif index == self._size:
            self.enqueue(data)
            return
        else:
            prev = self._head
            for _ in range(index - 1):
                prev = prev.next
            prev.next = Node(data, prev.next)
        self._size += 1

    def remove_where(self, predicate):
        """Hapus elemen pertama yang memenuhi predicate.
        Mengembalikan (data, indeks_asal) atau None jika tidak ada."""
        prev, node, index = None, self._head, 0
        while node is not None:
            if predicate(node.data):
                if prev is None:
                    self._head = node.next
                else:
                    prev.next = node.next
                if node is self._tail:
                    self._tail = prev
                self._size -= 1
                return node.data, index
            prev, node, index = node, node.next, index + 1
        return None


class WaitingQueue(Queue):
    """Anggota 2 - antrean kendaraan menunggu slot (elemen: WaitingEntry)."""

    def dequeue_for(self, category):
        """Ambil kendaraan paling awal (FIFO) yang kategorinya cocok dengan slot kosong."""
        found = self.remove_where(lambda e: e.vehicle.category == category)
        return found[0] if found else None

    def push_front(self, entry):
        """Kembalikan kendaraan ke posisi terdepan (dipakai undo)."""
        self.insert_at(0, entry)

    def remove_last(self):
        """Hapus kendaraan paling belakang (dipakai undo antrean)."""
        if self._tail is None:
            return None
        found = self.remove_where(lambda e: e is self._tail.data)
        return found[0]

    def remove(self, plate):
        """Keluarkan kendaraan dari antrean. Mengembalikan (entry, indeks_asal) atau None."""
        return self.remove_where(lambda e: e.vehicle.plate == plate)

    def insert(self, index, entry):
        self.insert_at(index, entry)

    def contains(self, plate):
        return any(e.vehicle.plate == plate for e in self.items())

    def show(self):
        if self.is_empty():
            return "Antrean kosong."
        lines = ["=== ANTREAN MENUNGGU ==="]
        for i, e in enumerate(self.items(), 1):
            lines.append(f"{i}. {e.vehicle.plate} ({e.vehicle.category}) - tiba {e.arrival_time:%H:%M}")
        return "\n".join(lines)
