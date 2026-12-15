"""Anggota 3 - ParkingGraph: graph berarah berbobot (adjacency list) untuk jalur parkir.

Vertex : Gerbang Masuk, Zona A/B/C, Gerbang Keluar.
Edge   : jalur antar-vertex beserta jarak (meter).
Operasi: add_zone, add_path, show_route (jarak terpendek), bfs, dfs, reachable.
Semua algoritma ditulis sendiri (tanpa heapq/networkx); BFS memakai Queue dan DFS memakai Stack
buatan sendiri.
"""
import math

from structures.queue import Queue
from structures.stack import Stack

ENTRY_NODE = "Gerbang Masuk"
EXIT_NODE = "Gerbang Keluar"


def zone_node(zone):
    return f"Zona {zone}"


class ParkingGraph:
    def __init__(self):
        self.adjacency = {}  # adjacency list: node -> {tetangga: jarak (meter)}

    def add_zone(self, name):
        self.adjacency.setdefault(name, {})

    def add_path(self, src, dst, distance, bidirectional=False):
        if distance <= 0:
            raise ValueError("Jarak jalur harus lebih dari 0.")
        self.add_zone(src)
        self.add_zone(dst)
        self.adjacency[src][dst] = distance
        if bidirectional:
            self.adjacency[dst][src] = distance

    def _check(self, node):
        if node not in self.adjacency:
            raise ValueError(f"Node '{node}' tidak ada di graph.")

    # ---------- jarak terpendek (Dijkstra sederhana, O(V^2)) ----------
    def _dijkstra(self, start):
        self._check(start)
        dist = {n: math.inf for n in self.adjacency}
        prev = {}
        dist[start] = 0
        visited = set()
        while True:
            current = None  # node belum dikunjungi dengan jarak terkecil
            for node in self.adjacency:
                if node not in visited and dist[node] < math.inf and (
                        current is None or dist[node] < dist[current]):
                    current = node
            if current is None:
                break
            visited.add(current)
            for neighbor, w in self.adjacency[current].items():
                if dist[current] + w < dist[neighbor]:
                    dist[neighbor] = dist[current] + w
                    prev[neighbor] = current
        return dist, prev

    def distances_from(self, start):
        return self._dijkstra(start)[0]

    def show_route(self, start, end):
        """Mengembalikan (daftar node rute terpendek, total jarak). Rute kosong jika tidak terhubung."""
        self._check(end)
        dist, prev = self._dijkstra(start)
        if dist[end] == math.inf:
            return [], math.inf
        path = [end]
        while path[-1] != start:
            path.append(prev[path[-1]])
        path.reverse()
        return path, dist[end]

    # ---------- traversal ----------
    def bfs(self, start):
        """Breadth-First Search: urutan node yang dikunjungi, melebar per tingkat (memakai Queue)."""
        self._check(start)
        order, seen = [], {start}
        queue = Queue()
        queue.enqueue(start)
        while not queue.is_empty():
            node = queue.dequeue()
            order.append(node)
            for neighbor in self.adjacency[node]:
                if neighbor not in seen:
                    seen.add(neighbor)
                    queue.enqueue(neighbor)
        return order

    def dfs(self, start):
        """Depth-First Search: urutan node yang dikunjungi, menyusuri sedalam mungkin (memakai Stack)."""
        self._check(start)
        order, seen = [], set()
        stack = Stack()
        stack.push(start)
        while not stack.is_empty():
            node = stack.pop()
            if node in seen:
                continue
            seen.add(node)
            order.append(node)
            for neighbor in reversed(list(self.adjacency[node])):  # agar urutan sama dengan daftar tetangga
                if neighbor not in seen:
                    stack.push(neighbor)
        return order

    def reachable(self, start, end):
        return end in self.bfs(start)

    def describe(self):
        lines = ["=== JALUR ANTAR-ZONA (adjacency list, jarak dalam meter) ==="]
        for node, edges in self.adjacency.items():
            if edges:
                lines.append(f"{node}: " + ", ".join(f"{dst} ({w} m)" for dst, w in edges.items()))
            else:
                lines.append(f"{node}: (tidak ada jalur keluar)")
        return "\n".join(lines)


def build_default_graph(zone_names):
    """Gerbang masuk -> zona pertama; zona berurutan dua arah; setiap zona -> gerbang keluar."""
    g = ParkingGraph()
    g.add_zone(ENTRY_NODE)
    for z in zone_names:
        g.add_zone(zone_node(z))
    g.add_zone(EXIT_NODE)
    g.add_path(ENTRY_NODE, zone_node(zone_names[0]), 10)
    for a, b in zip(zone_names, zone_names[1:]):
        g.add_path(zone_node(a), zone_node(b), 15, bidirectional=True)
    for i, z in enumerate(zone_names):
        g.add_path(zone_node(z), EXIT_NODE, max(10, 30 - 10 * i))
    return g
