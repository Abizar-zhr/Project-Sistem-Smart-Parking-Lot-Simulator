"""Node dasar untuk struktur data yang diimplementasikan sendiri."""


class Node:
    """Node single linked: dipakai oleh Stack dan Queue."""
    __slots__ = ("data", "next")

    def __init__(self, data, next=None):
        self.data = data
        self.next = next


class HistoryNode:
    """Node doubly linked (prev-next): dipakai oleh riwayat parkir."""
    __slots__ = ("record", "prev", "next")

    def __init__(self, record):
        self.record = record
        self.prev = None
        self.next = None
