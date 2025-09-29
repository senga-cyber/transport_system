import sqlite3
import os
import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from utils.chemin import chemin_absolu

dossier = chemin_absolu("transport_data")
DB_NAME = os.path.join("C:/xampp/htdocs/transport_data", "transport.db")

def connect_db():
    return sqlite3.connect(DB_NAME)

def create_tables():
    conn = connect_db()
    cursor = conn.cursor()

    # Table lignes
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS lignes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lieu_depart TEXT NOT NULL,
            destination TEXT NOT NULL,
            heure_depart TEXT NOT NULL,
            capacite INTEGER DEFAULT 80
        )
    ''')

    # Table passagers
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS passagers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL
        )
    ''')

    # Table tickets (sans prix ici — colonne ajoutée plus bas si manquante)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            passager_id INTEGER,
            ligne_id INTEGER,
            date_depart TEXT NOT NULL,
            heure_depart TEXT NOT NULL,
            numero_siege INTEGER,
            qr_code TEXT,
            status TEXT DEFAULT 'non_utilise',
            ticket_id TEXT UNIQUE,
            FOREIGN KEY (passager_id) REFERENCES passagers(id),
            FOREIGN KEY (ligne_id) REFERENCES lignes(id)
        )
    ''')

    # ✅ Vérifier et ajouter la colonne `prix` si elle n'existe pas
    cursor.execute("PRAGMA table_info(tickets);")
    colonnes = [col[1] for col in cursor.fetchall()]
    if "prix" not in colonnes:
        cursor.execute("ALTER TABLE tickets ADD COLUMN prix INTEGER DEFAULT 0;")
        print("✅ Colonne 'prix' ajoutée à la table tickets.")
    else:
        print("ℹ️ Colonne 'prix' déjà présente.")

    conn.commit()
    conn.close()
    print("✅ Toutes les tables sont prêtes.")

if __name__ == "__main__":
    create_tables()
def ajouter_colonne_prix():
    conn = connect_db()
    cursor = conn.cursor()
    try:
        cursor.execute("ALTER TABLE tickets ADD COLUMN prix INTEGER DEFAULT 0")
        print("✅ Colonne 'prix' ajoutée avec succès.")
    except sqlite3.OperationalError:
        print("ℹ️ La colonne 'prix' existe déjà.")
    conn.commit()
    conn.close()

if __name__ == "__main__":
    create_tables()
    ajouter_colonne_prix()
