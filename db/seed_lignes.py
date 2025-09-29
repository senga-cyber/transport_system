# db/seed_lignes.py

from database import connect_db
lubumbashi = "Lubumbashi"
kolwezi = "Kolwezi"
likasi = "Likasi"
def ajouter_lignes():
    lignes = [
        ("lubumbashi", "kolwezi", "05:30"),
        ("lubumbashi", "kolwezi", "06:00"),
        ("lubumbashi", "kolwezi", "07:30"),
        ("lubumbashi", "kolwezi", "09:00"),
        ("lubumbashi", "kolwezi", "12:00"),
        ("lubumbashi", "kolwezi", "14:00"),
        ("lubumbashi", "Kolwezi", "15:00"),
        ("lubumbashi", "likasi", "05:30"),
        ("lubumbashi", "likasi", "06:00"),
        ("lubumbashi", "likasi", "07:30"),
        ("lubumbashi", "likasi", "09:00"),
        ("lubumbashi", "likasi", "12:00"),
        ("lubumbashi", "likasi", "14:00"),
        ("lubumbashi", "likasi", "15:00"),
        ("kolwezi", "Lubumbashi", "05:30"),
        ("kolwezi", "Lubumbashi", "06:00"),
        ("kolwezi", "Lubumbashi", "07:30"),
        ("kolwezi", "Lubumbashi", "09:00"),
        ("kolwezi", "Lubumbashi", "12:00"),
        ("kolwezi", "Lubumbashi", "14:00"),
        ("kolwezi", "Lubumbashi", "15:00"),
        ("kolwezi", "likasi", "05:30"),
        ("kolwezi", "likasi", "06:00"),
        ("kolwezi", "likasi", "07:30"),
        ("kolwezi", "likasi", "09:00"),
        ("kolwezi", "likasi", "12:00"),
        ("kolwezi", "likasi", "14:00"),
        ("kolwezi", "likasi", "15:00")
    ]

    conn = connect_db()
    cursor = conn.cursor()

    for depart, destination, heure in lignes:
        cursor.execute('''
            INSERT INTO lignes (lieu_depart, destination, heure_depart)
            VALUES (?, ?, ?)
        ''', (depart, destination, heure))

    conn.commit()
    conn.close()
    print("✅ Lignes ajoutées avec succès.")

if __name__ == "__main__":
    ajouter_lignes()
