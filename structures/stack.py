"""Stack (LIFO) berbasis single linked list, diimplementasikan sendiri.

Stack      : struktur generik (push, pop, peek, is_empty, size).
AuditStack : Stack untuk aksi terakhir; dipakai undo dan audit.
"""
from models.node import Node


class Stack:
    def __init__(self):
        self._top = None  # node paling atas
        self._size = 0

    def __len__(self):
        return self._size

    def is_empty(self):
        return self._top is None

    def push(self, data):
        self._top = Node(data, self._top)
        self._size += 1

    def pop(self):
        """Ambil elemen teratas; None jika stack kosong."""
        if self._top is None:
            return None
        node = self._top
        self._top = node.next
        self._size -= 1
        return node.data

    def peek(self):
        """Lihat elemen teratas tanpa mengambilnya; None jika kosong."""
        return self._top.data if self._top else None

    def items(self):
        """Isi stack dari yang teratas (terbaru) ke terbawah (terlama)."""
        out, node = [], self._top
        while node is not None:
            out.append(node.data)
            node = node.next
        return out


class AuditStack(Stack):
    """Anggota 3 - stack aksi terakhir (ENTRY, EXIT, QUEUE, QUEUE_CANCEL) untuk undo/audit."""
