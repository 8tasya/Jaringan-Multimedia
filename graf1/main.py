from py2neo import Graph, Node, Relationship
import pandas as pd
import os

try:
    # ======== Path ke folder datasets ========
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    DATASET_DIR = os.path.join(BASE_DIR, "datasets")

    # ======== Koneksi ke Neo4j ========
    print("🔌 Menghubungkan ke Neo4j...")
    graph = Graph("bolt://localhost:7687", auth=("neo4j", "88888888"))
    print("✅ Koneksi berhasil!")

    # ======== Bersihkan semua data lama ========
    graph.run("MATCH (n) DETACH DELETE n")
    print("🧹 Semua data lama telah dihapus dari Neo4j.")

    # ======== IMPORT NODE SECTION ========
    print("👥 Importing Users...")
    df_users = pd.read_csv(os.path.join(DATASET_DIR, "users.csv"))
    for _, row in df_users.iterrows():
        graph.merge(Node("User", **row.to_dict()), "User", "userId")
    print("✅ Users imported.")

    print("👕 Importing Teams...")
    df_teams = pd.read_csv(os.path.join(DATASET_DIR, "teams.csv"))
    for _, row in df_teams.iterrows():
        graph.merge(Node("Team", **row.to_dict()), "Team", "teamId")
    print("✅ Teams imported.")

    print("🏟️ Importing Stadiums...")
    df_stadiums = pd.read_csv(os.path.join(DATASET_DIR, "stadiums.csv"))
    for _, row in df_stadiums.iterrows():
        graph.merge(Node("Stadium", **row.to_dict()), "Stadium", "stadiumId")
    print("✅ Stadiums imported.")

    print("🏆 Importing Matches...")
    df_matches = pd.read_csv(os.path.join(DATASET_DIR, "matches.csv"))
    for _, row in df_matches.iterrows():
        graph.merge(Node("Match", **row.to_dict()), "Match", "matchId")
    print("✅ Matches imported.")

    print("🎫 Importing Tickets...")
    df_tickets = pd.read_csv(os.path.join(DATASET_DIR, "tickets.csv"))
    for _, row in df_tickets.iterrows():
        graph.merge(Node("Ticket", **row.to_dict()), "Ticket", "ticketId")
    print("✅ Tickets imported.")

    print("🧾 Importing Purchases...")
    df_purchases = pd.read_csv(os.path.join(DATASET_DIR, "purchases.csv"))
    for _, row in df_purchases.iterrows():
        graph.merge(Node("Purchase", **row.to_dict()), "Purchase", "purchaseId")
    print("✅ Purchases imported.")

    # ======== IMPORT RELATIONSHIPS SECTION ========
    def create_rel(from_label, from_key, to_label, to_key, rel_type, csv_file):
        print(f"🔗 Membuat relasi {rel_type}...")
        df = pd.read_csv(os.path.join(DATASET_DIR, csv_file))
        for _, row in df.iterrows():
            start = graph.nodes.match(from_label, **{from_key: row[from_key]}).first()
            end = graph.nodes.match(to_label, **{to_key: row[to_key]}).first()
            if start and end:
                graph.merge(Relationship(start, rel_type, end))
        print(f"✅ Relasi {rel_type} selesai.")

    create_rel("User", "userId", "Purchase", "purchaseId", "MADE_PURCHASE", "user_purchase.csv")
    create_rel("Purchase", "purchaseId", "Ticket", "ticketId", "CONTAINS", "purchase_ticket.csv")
    create_rel("Ticket", "ticketId", "Match", "matchId", "FOR_MATCH", "ticket_match.csv")
    create_rel("Match", "matchId", "Stadium", "stadiumId", "PLAYED_AT", "match_stadium.csv")

    # Special case: Match -> HOME_TEAM & AWAY_TEAM -> Team
    print("🏠 Relasi HOME_TEAM & AWAY_TEAM...")
    df_match_team = pd.read_csv(os.path.join(DATASET_DIR, "match_team.csv"))
    for _, row in df_match_team.iterrows():
        match = graph.nodes.match("Match", matchId=row["matchId"]).first()
        home = graph.nodes.match("Team", teamId=row["homeTeamId"]).first()
        away = graph.nodes.match("Team", teamId=row["awayTeamId"]).first()
        if match and home:
            graph.merge(Relationship(match, "HOME_TEAM", home))
        if match and away:
            graph.merge(Relationship(match, "AWAY_TEAM", away))
    print("✅ HOME_TEAM & AWAY_TEAM selesai.")

    print("\n🎉 Semua data berhasil diimpor ke Neo4j!")

except Exception as e:
    print("❌ Terjadi error:", e)
