from neo4j import GraphDatabase
import pandas as pd
import matplotlib.pyplot as plt
import networkx as nx
from collections import Counter
import time

# --- Koneksi ke Neo4j Lokal ---
uri = "bolt://127.0.0.1:7687"
username = "neo4j"
password = "Uastasya8"
driver = GraphDatabase.driver(uri, auth=(username, password))

# --- Ambil Data Bentrok ---
query = """
MATCH (a:Matkul)-[r:BENTROK]->(b:Matkul)
RETURN a.kode AS matkul1, b.kode AS matkul2, r.frekuensi AS frekuensi
"""

with driver.session() as session:
    results = session.run(query)
    edges = [(record['matkul1'], record['matkul2'], record['frekuensi']) for record in results]

    # Ambil semua node matkul (termasuk yang tidak bertabrakan)
    all_matkul_query = "MATCH (m:Matkul) RETURN m.kode AS kode"
    all_matkul_results = session.run(all_matkul_query)
    all_matkul = {record["kode"] for record in all_matkul_results}

driver.close()

# --- Bangun Graf Konflik ---
G = nx.Graph()
for m1, m2, freq in edges:
    G.add_edge(m1, m2, weight=freq)

# Tambahkan matkul yang tidak bertabrakan ke graf
for matkul in all_matkul:
    if matkul not in G.nodes():
        G.add_node(matkul)

# --- Pewarnaan Graf: Welsh-Powell ---
def welsh_powell(graph):
    sorted_nodes = sorted(graph.degree, key=lambda x: x[1], reverse=True)
    color_map = {}
    current_color = 0
    for node, _ in sorted_nodes:
        if node not in color_map:
            color_map[node] = current_color
            for other, _ in sorted_nodes:
                if other not in color_map and all(color_map.get(neigh) != current_color for neigh in graph.neighbors(other)):
                    color_map[other] = current_color
            current_color += 1
    return color_map

start = time.time()
coloring = welsh_powell(G)
end = time.time()

# --- Visualisasi Pewarnaan Slot Waktu ---
color_palette = plt.cm.tab20.colors
node_colors = [color_palette[coloring[n] % len(color_palette)] for n in G.nodes()]

plt.figure(figsize=(16, 12))
pos = nx.spring_layout(G, seed=42, k=0.6, center=(0, 0))  # Posisi tengah
nx.draw(G, pos, with_labels=True, node_color=node_colors, node_size=500, edge_color='gray', font_size=9, font_weight='bold')
plt.title("Pewarnaan Matkul Berdasarkan Konflik Ujian", fontsize=14, pad=20)
plt.axis("off")
plt.tight_layout()
plt.show()

# --- Statistik Pewarnaan Slot ---
slot_total = len(set(coloring.values()))
print(f"\n🔵 Jumlah slot waktu minimum (Welsh-Powell): {slot_total}")

# --- Batas Teoritis (Chromatic Number Upper Bound) ---
max_degree = max(dict(G.degree()).values())
chromatic_bound = max_degree + 1
print(f"🟡 Batas atas teoritis (Chromatic Upper Bound): {chromatic_bound}")

# --- Cek Konflik yang Tersisa ---
conflict_count = sum(1 for u, v in G.edges() if coloring[u] == coloring[v])
total_edges = G.number_of_edges()
conflict_percent = (conflict_count / total_edges) * 100
print(f"🔴 Konflik tersisa setelah pewarnaan: {conflict_count} edge ({conflict_percent:.2f}%)")

# --- Keseimbangan Beban Slot ---
slot_distribution = Counter(coloring.values())
print("\n🟢 Distribusi jumlah matkul per slot:")
for slot, count in sorted(slot_distribution.items()):
    print(f"  Slot {slot}: {count} matkul")

# --- Grafik Distribusi Slot Waktu ---
plt.bar(slot_distribution.keys(), slot_distribution.values(), color='lightcoral')
plt.xlabel("Slot Waktu")
plt.ylabel("Jumlah Matkul")
plt.title("Distribusi Jumlah Matkul per Slot")
plt.show()

# --- Matkul yang Tidak Bertabrakan (Tidak Punya Edge) ---
matkul_tak_berbenturan = [m for m in G.nodes() if G.degree[m] == 0]
print(f"\n🔶 Matkul tanpa konflik (tidak punya edge): {len(matkul_tak_berbenturan)} matkul")
print("Kode matkul bebas konflik:")
print(", ".join(sorted(matkul_tak_berbenturan)))

# --- Perbandingan dengan Greedy Coloring ---
def greedy_coloring(graph):
    coloring = {}
    for node in graph.nodes():
        neighbor_colors = {coloring[n] for n in graph.neighbors(node) if n in coloring}
        for color in range(len(graph)):
            if color not in neighbor_colors:
                coloring[node] = color
                break
    return coloring

start_greedy = time.time()
greedy_result = greedy_coloring(G)
end_greedy = time.time()
greedy_slots = len(set(greedy_result.values()))
print(f"\n [Greedy Algorithm]")
print(f"  Jumlah slot waktu (greedy): {greedy_slots}")
print(f"  Waktu komputasi: {end_greedy - start_greedy:.4f} detik")

# --- Tabel Perbandingan Final ---
print("\n📊 Perbandingan Algoritma:")
print(f"  Welsh-Powell  → {slot_total} slot  | Waktu: {end - start:.4f} detik")
print(f"  Greedy        → {greedy_slots} slot  | Waktu: {end_greedy - start_greedy:.4f} detik")

