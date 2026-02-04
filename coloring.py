import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import networkx as nx
from neo4j import GraphDatabase
import tkinter as tk
from tkinter import ttk

# Koneksi ke Neo4j
uri = "bolt://localhost:7687"
username = "neo4j"
password = "8Agustus"
driver = GraphDatabase.driver(uri, auth=(username, password))

# 5 QUERY REKOMENDASI PARKIR (READ-ONLY)
QUERIES = {
    "Lokasi Favorit (Jumlah Tiket Terbanyak)": """
        MATCH (t:ParkingTicket)-[:PARKED_AT]->(l:Location)
        RETURN l.name AS lokasi, COUNT(*) AS jumlah
        ORDER BY jumlah DESC
        LIMIT 10;
    """,
    "Lokasi Saat Cuaca Hujan": """
        MATCH (t:ParkingTicket)-[:PARKED_AT]->(l:Location)
        WHERE t.cuaca = 'Hujan'
        RETURN l.name AS lokasi, COUNT(*) AS jumlah
        ORDER BY jumlah DESC
        LIMIT 10;
    """,
    "Lokasi Favorit Wanita ": """
        MATCH (u:User)-[:HAS_TICKET]->(t:ParkingTicket)-[:PARKED_AT]->(l:Location),
              (u)-[:OWNS]->(v:Vehicle)
        WHERE u.gender = 'Perempuan' AND v.type = 'Motor'
        RETURN l.name AS lokasi, COUNT(*) AS jumlah
        ORDER BY jumlah DESC
        LIMIT 10;
    """,
    "Lokasi Ramah Keluarga (Mobil Non-Jam Sibuk)": """
        MATCH (u:User)-[:HAS_TICKET]->(t:ParkingTicket)-[:PARKED_AT]->(l:Location)
        WHERE t.jenisKendaraan = 'Mobil'
          AND t.paid = true
          AND (time(t.entryTime).hour < 10 OR time(t.entryTime).hour > 16)
        RETURN l.name AS lokasi, COUNT(*) AS jumlah
        ORDER BY jumlah DESC
        LIMIT 10;
    """,
    "Lokasi Paling Ramai di Jam Sibuk": """
        MATCH (t:ParkingTicket)-[:PARKED_AT]->(l:Location)
        WHERE (time(t.entryTime).hour >= 7 AND time(t.entryTime).hour <= 9)
           OR (time(t.entryTime).hour >= 16 AND time(t.entryTime).hour <= 18)
        RETURN l.name AS lokasi, COUNT(*) AS jumlah
        ORDER BY jumlah DESC
        LIMIT 10;
    """
}

# Ambil data dari Neo4j (read-only)
def get_data(query):
    with driver.session() as session:
        result = session.run(query)
        return [(record["lokasi"], record["jumlah"]) for record in result]

# Fungsi untuk menggambar graf
def draw_graph(lokasi_data, title="Visualisasi Lokasi Parkir"):
    G = nx.Graph()

    for lokasi, jumlah in lokasi_data:
        if jumlah >= 5:
            warna = 'red'
        elif jumlah >= 3:
            warna = 'yellow'
        else:
            warna = 'green'
        G.add_node(lokasi, size=jumlah * 300, color=warna, jumlah=jumlah)

    pos = nx.spring_layout(G, seed=42)
    warna_node = [G.nodes[n]['color'] for n in G.nodes()]
    ukuran_node = [G.nodes[n]['size'] for n in G.nodes()]

    plt.figure(figsize=(10, 7))
    nx.draw(G, pos, with_labels=False, node_color=warna_node, node_size=ukuran_node,
            edge_color='gray', font_weight='bold', font_size=10)

    # Label jumlah parkir per node
    labels = {n: f"{n}\n{G.nodes[n]['jumlah']}" for n in G.nodes()}
    nx.draw_networkx_labels(G, pos, labels=labels, font_size=9)

    # Legenda warna
    legend_patches = [
        mpatches.Patch(color='red', label='Ramai (≥5)'),
        mpatches.Patch(color='yellow', label='Sedang (3–4)'),
        mpatches.Patch(color='green', label='Sepi (≤2)')
    ]
    plt.legend(handles=legend_patches, loc='lower right')
    plt.title(title, fontsize=14)
    plt.axis('off')
    plt.show()

# GUI Tkinter
def on_select_dropdown(*args):
    pilihan = dropdown_var.get()
    data = get_data(QUERIES[pilihan])
    draw_graph(data, title=pilihan)

root = tk.Tk()
root.title("Visualisasi Pewarnaan Lokasi Parkir")
root.geometry("520x150")

label = tk.Label(root, text="Pilih Rekomendasi Parkir:", font=("Arial", 12))
label.pack(pady=10)

dropdown_var = tk.StringVar()
dropdown = ttk.Combobox(root, textvariable=dropdown_var, state="readonly", width=50, font=("Arial", 10))
dropdown["values"] = list(QUERIES.keys())
dropdown.current(0)
dropdown.bind("<<ComboboxSelected>>", on_select_dropdown)
dropdown.pack(pady=10)

# Tampilkan grafik pertama saat program dibuka
first_data = get_data(QUERIES[dropdown_var.get()])
draw_graph(first_data, title=dropdown_var.get())

root.mainloop()
driver.close()
