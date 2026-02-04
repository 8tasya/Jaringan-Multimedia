from py2neo import Graph, Node, Relationship
import pandas as pd
import os

try:
    # ======== Path ke folder datasets ========
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    DATASET_DIR = os.path.join(BASE_DIR, "datasets")

    # ======== Koneksi ke Neo4j ========
    print("🔌 Menghubungkan ke Neo4j...")
    graph = Graph("bolt://localhost:7687", auth=("neo4j", "12345678"))
    print("✅ Koneksi berhasil!")

    # ======== Bersihkan data lama ========
    graph.run("MATCH (n) DETACH DELETE n")
    print("🧹 Semua data lama di Neo4j sudah dihapus.")

    # ======== Import User Node ========
    print("👤 Mengimpor data User...")
    df_user = pd.read_csv(os.path.join(DATASET_DIR, "user.csv"))
    for _, row in df_user.iterrows():
        node = Node("User",
                    userId=row['userId'],
                    name=row['name'],
                    gender=row['gender'],
                    email=row['email'])
        graph.merge(node, "User", "userId")
    print("✅ User berhasil diimpor.")

    # ======== Import Location Node ========
    print("📍 Mengimpor data Location...")
    df_loc = pd.read_csv(os.path.join(DATASET_DIR, "location.csv"))
    for _, row in df_loc.iterrows():
        node = Node("Location", name=row['name'])
        graph.merge(node, "Location", "name")
    print("✅ Location berhasil diimpor.")

    # ======== Import Vehicle Node ========
    print("🚗 Mengimpor data Vehicle...")
    df_vehicle = pd.read_csv(os.path.join(DATASET_DIR, "vehicle.csv"))
    for _, row in df_vehicle.iterrows():
        node = Node("Vehicle",
                    vehicleId=row['vehicleId'],
                    type=row['type'])
        graph.merge(node, "Vehicle", "vehicleId")
    print("✅ Vehicle berhasil diimpor.")

    # ======== Import ParkingTicket Node ========
    print("🎫 Mengimpor data ParkingTicket...")
    df_ticket = pd.read_csv(os.path.join(DATASET_DIR, "ticket.csv"))
    df_ticket.drop_duplicates(subset='ticketId', keep='first', inplace=True)
    for _, row in df_ticket.iterrows():
        node = Node("ParkingTicket",
                    ticketId=row['ticketId'],
                    entryTime=row['entryTime'],
                    exitTime=row['exitTime'],
                    paid=bool(row['paid']),
                    vehicleType=row['vehicleType'],
                    cuaca=row.get('cuaca', None))
        graph.merge(node, "ParkingTicket", "ticketId")
    print("✅ ParkingTicket berhasil diimpor.")

    # ======== Import relasi HAS_TICKET ========
    print("🔗 Membuat relasi HAS_TICKET...")
    df_rel1 = pd.read_csv(os.path.join(DATASET_DIR, "relasi_has_ticket.csv"))
    for _, row in df_rel1.iterrows():
        user = graph.nodes.match("User", userId=row['userId']).first()
        ticket = graph.nodes.match("ParkingTicket", ticketId=row['ticketId']).first()
        if user and ticket:
            rel = Relationship(user, "HAS_TICKET", ticket)
            graph.merge(rel)
    print("✅ Relasi HAS_TICKET berhasil dibuat.")

    # ======== Import relasi PARKED_AT ========
    print("🅿️ Membuat relasi PARKED_AT...")
    df_rel2 = pd.read_csv(os.path.join(DATASET_DIR, "relasi_parked_at.csv"))
    for _, row in df_rel2.iterrows():
        ticket = graph.nodes.match("ParkingTicket", ticketId=row['ticketId']).first()
        loc = graph.nodes.match("Location", name=row['location']).first()
        if ticket and loc:
            rel = Relationship(ticket, "PARKED_AT", loc)
            graph.merge(rel)
    print("✅ Relasi PARKED_AT berhasil dibuat.")

    # ======== Import relasi OWNS ========
    print("🔗 Membuat relasi OWNS...")
    df_rel3 = pd.read_csv(os.path.join(DATASET_DIR, "relasi_owns.csv"))
    for _, row in df_rel3.iterrows():
        user = graph.nodes.match("User", userId=row['userId']).first()
        vehicle = graph.nodes.match("Vehicle", vehicleId=row['vehicleId']).first()
        if user and vehicle:
            rel = Relationship(user, "OWNS", vehicle)
            graph.merge(rel)
    print("✅ Relasi OWNS berhasil dibuat.")

    print("\n🎉 Semua data berhasil diimpor ke Neo4j!")

except Exception as e:
    print("❌ Terjadi error:", e)
