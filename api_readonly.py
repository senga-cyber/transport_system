from flask import Flask, jsonify
import sqlite3

app = Flask(__name__)
DB_PATH = "C:/xampp/htdocs/transport_data/transport.db"

@app.route("/tickets", methods=["GET"])
def get_tickets():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT t.ticket_id, p.nom, l.lieu_depart, l.destination, t.date_depart, t.heure_depart, t.numero_siege
        FROM tickets t
        JOIN passagers p ON t.passager_id = p.id
        JOIN lignes l ON t.ligne_id = l.id
        ORDER BY t.id DESC LIMIT 20
    """)
    rows = cursor.fetchall()
    conn.close()
    return jsonify(rows)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
