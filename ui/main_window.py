import tkinter as tk
from tkcalendar import DateEntry
from tkinter import ttk, messagebox
from datetime import date
from PIL import Image, ImageTk
import sqlite3
import sys, os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from db.database import connect_db

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'utils')))
from utils.ticket_pdf import generer_ticket_pdf, imprimer_pdf_temporaire
from utils.chemin import chemin_absolu

logo_path = chemin_absolu("logo.png")


# --- Fonctions ---
def get_lignes():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, lieu_depart, destination, heure_depart FROM lignes")
    lignes = cursor.fetchall()
    conn.close()
    return lignes

def get_next_seat(ligne_id):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT capacite FROM lignes WHERE id = ?", (ligne_id,))
    capacite = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM tickets WHERE ligne_id = ?", (ligne_id,))
    nb_tickets = cursor.fetchone()[0]
    conn.close()
    return nb_tickets + 1 if nb_tickets < capacite else None

def get_prix_trajet(depart, destination):
    trajet = f"{depart.lower()}->{destination.lower()}"
    if trajet in ["lubumbashi->kolwezi", "kolwezi->lubumbashi"]:
        return 30000
    elif trajet in ["kolwezi->likasi", "likasi->kolwezi", "lubumbashi->likasi", "likasi->lubumbashi"]:
        return 15000
    else:
        return 0

def enregistrer_passager_et_imprimer():
    nom = entry_nom.get()
    ligne_index = combo_ligne.current()
    heure_depart = combo_heure.get()

    if ligne_index == -1 or not heure_depart or not nom.strip():
        messagebox.showerror("Erreur", "Veuillez remplir tous les champs obligatoires.")
        return

    ligne = lignes[ligne_index]
    ligne_id, lieu_depart, destination, _ = ligne
    prix = get_prix_trajet(lieu_depart, destination)
    date_depart = date.today().strftime("%Y-%m-%d")
    numero_siege = get_next_seat(ligne_id)

    if numero_siege is None:
        messagebox.showwarning("Complet", "Tous les sièges sont pris pour cette ligne.")
        return

    id_ticket = f"{destination.upper()}{date_depart.replace('-', '')}{numero_siege}{nom[:2].upper()}"

    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO passagers (nom) VALUES (?)", (nom,))
    passager_id = cursor.lastrowid

    cursor.execute("""
        INSERT INTO tickets (
            passager_id, ligne_id, date_depart, heure_depart,
            numero_siege, qr_code, ticket_id, prix
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        passager_id, ligne_id, date_depart, heure_depart,
        numero_siege, id_ticket, id_ticket, prix
    ))
    conn.commit()
    conn.close()

    # Générer le ticket temporairement et lancer l'impression sans enregistrer le PDF
    imprimer_pdf_temporaire(
        nom=nom,
        depart=lieu_depart,
        destination=destination,
        heure=heure_depart,
        date=date_depart,
        siege=numero_siege,
        ticket_id=id_ticket
    )

    messagebox.showinfo("Succès", f"Ticket imprimé pour {nom} (Siège {numero_siege})")
    entry_nom.delete(0, tk.END)
    actualiser_table()
    actualiser_total_journalier()

def apercu_ticket():
    nom = entry_nom.get()
    ligne_index = combo_ligne.current()
    heure_depart = combo_heure.get()

    if ligne_index == -1 or not nom or not heure_depart:
        messagebox.showwarning("Incomplet", "Veuillez remplir tous les champs pour l'aperçu.")
        return

    ligne = lignes[ligne_index]
    ligne_id, lieu_depart, destination, _ = ligne
    prix = get_prix_trajet(lieu_depart, destination)
    date_depart = date.today().strftime("%Y-%m-%d")
    numero_siege = get_next_seat(ligne_id)

    id_ticket = f"{destination.upper()}{date_depart.replace('-', '')}{numero_siege}{nom[:2].upper()}"

    # Enregistrement en base
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO passagers (nom) VALUES (?)", (nom,))
    passager_id = cursor.lastrowid
    cursor.execute("""
        INSERT INTO tickets (
            passager_id, ligne_id, date_depart, heure_depart,
            numero_siege, qr_code, ticket_id, prix
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        passager_id, ligne_id, date_depart, heure_depart,
        numero_siege, id_ticket, id_ticket, prix
    ))
    conn.commit()
    conn.close()

    # Générer le fichier PDF stocké localement
    generer_ticket_pdf(
        nom=nom,
        depart=lieu_depart,
        destination=destination,
        heure=heure_depart,
        date=date_depart,
        siege=numero_siege,
        ticket_id=id_ticket
    )

    messagebox.showinfo("Aperçu", f"Ticket PDF généré pour {nom} (sans impression).")
    entry_nom.delete(0, tk.END)
    actualiser_table()
    actualiser_total_journalier()

def actualiser_table(nom_recherche='', date_filtre=''):
    for i in tree.get_children():
        tree.delete(i)

    conn = connect_db()
    cursor = conn.cursor()
    query = """
        SELECT t.ticket_id, p.nom, l.lieu_depart, l.destination,
               t.heure_depart, t.numero_siege, t.prix
        FROM tickets t
        JOIN passagers p ON t.passager_id = p.id
        JOIN lignes l ON t.ligne_id = l.id
        WHERE 1=1
    """
    params = []

    if nom_recherche:
        query += " AND p.nom LIKE ?"
        params.append(f"%{nom_recherche}%")

    if date_filtre:
        query += " AND t.date_depart = ?"
        params.append(date_filtre)

    query += " ORDER BY t.id DESC LIMIT 50"
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()

    for row in rows:
        tree.insert("", tk.END, values=row)

def filtrer():
    nom = entry_search.get()
    date_val = date_picker.get_date().strftime("%Y-%m-%d") if date_picker.get() else ''
    actualiser_table(nom_recherche=nom, date_filtre=date_val)

def actualiser_total_journalier():
    today = date.today().strftime("%Y-%m-%d")
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT SUM(prix) FROM tickets WHERE date_depart = ?", (today,))
    total = cursor.fetchone()[0] or 0
    conn.close()
    label_total_journalier.config(text=f"💰 Total du jour : {total} FC")

# --- UI ---
root = tk.Tk()
root.title("Enregistrement Passager")
root.geometry("1200x750")
root.configure(bg="#f0f4f8")

frame = ttk.Frame(root, padding=20)
frame.pack(fill=tk.BOTH, expand=True)

# Logo
# Logo
if getattr(sys, 'frozen', False):
    logo_path = os.path.join(sys._MEIPASS, "logo.png")
else:
    logo_path = os.path.join(os.path.dirname(__file__), "..", "logo.png")

try:
    logo_img = Image.open(logo_path).resize((80, 80))
    logo_photo = ImageTk.PhotoImage(logo_img)
    tk.Label(frame, image=logo_photo).grid(row=0, column=0, sticky="w")
except:
    tk.Label(frame, text="LUMIÈRE TRANS", font=("Helvetica", 18, "bold")).grid(row=0, column=0, sticky="w")

# Formulaire
tk.Label(frame, text="Nom du passager").grid(row=1, column=0, sticky="w")
entry_nom = tk.Entry(frame)
entry_nom.grid(row=1, column=1, padx=10, pady=5)

tk.Label(frame, text="Ligne (Départ > Destination)").grid(row=2, column=0, sticky="w")
combo_ligne = ttk.Combobox(frame, width=50)
combo_ligne.grid(row=2, column=1, padx=10, pady=5)
lignes = get_lignes()
combo_ligne['values'] = [f"{d[1]} > {d[2]} @ {d[3]}" for d in lignes]

tk.Label(frame, text="Heure de départ").grid(row=3, column=0, sticky="w")
combo_heure = ttk.Combobox(frame, values=[
    "05:30", "06:00", "07:30", "09:00", "12:00", "14:00", "15:00"
])
combo_heure.grid(row=3, column=1, padx=10, pady=5)

# Boutons
tk.Button(frame, text="🧾 Voir aperçu ticket", command=apercu_ticket).grid(row=4, column=0, pady=10)
tk.Button(frame, text="🖨️ Générer et Imprimer", command=enregistrer_passager_et_imprimer).grid(row=4, column=1, pady=10, sticky="w")
def reimprimer_ticket_selectionne():
    item = tree.focus()
    if not item:
        messagebox.showwarning("Aucune sélection", "Veuillez sélectionner un ticket dans la liste.")
        return

    valeurs = tree.item(item, 'values')
    if not valeurs or len(valeurs) < 7:
        messagebox.showerror("Erreur", "Impossible de récupérer les informations du ticket sélectionné.")
        return

    ticket_id, nom, depart, destination, heure, siege, _ = valeurs
    date_ajd = date.today().strftime("%Y-%m-%d")

    imprimer_pdf_temporaire(
        nom=nom,
        depart=depart,
        destination=destination,
        heure=heure,
        date=date_ajd,
        siege=siege,
        ticket_id=ticket_id
    )

    messagebox.showinfo("Réimpression", f"Ticket réimprimé pour {nom}.")
tk.Button(frame, text="🖨️ Réimprimer le ticket", command=reimprimer_ticket_selectionne).grid(row=4, column=2, pady=10, sticky="e")

# Recherche
recherche_frame = ttk.LabelFrame(frame, text="🔍 Rechercher un ticket")
recherche_frame.grid(row=5, column=0, columnspan=3, sticky="ew", padx=5, pady=10)

ttk.Label(recherche_frame, text="Nom :").grid(row=0, column=0, padx=5)
entry_search = ttk.Entry(recherche_frame, width=30)
entry_search.grid(row=0, column=1, padx=5)

ttk.Label(recherche_frame, text="Date :").grid(row=0, column=2, padx=5)
date_picker = DateEntry(recherche_frame, width=12, background='darkblue', foreground='white', borderwidth=2)
date_picker.grid(row=0, column=3, padx=5)

ttk.Button(recherche_frame, text="Rechercher", command=filtrer).grid(row=0, column=4, padx=10)

# Tableau Treeview
columns = ("ticket_id", "nom", "départ", "destination", "heure", "siège", "prix")
tree = ttk.Treeview(frame, columns=columns, show="headings", height=10)
for col in columns:
    tree.heading(col, text=col.title())
    tree.column(col, width=110)
tree.grid(row=6, column=0, columnspan=3, pady=20, sticky="nsew")

# Total journalier
label_total_journalier = tk.Label(
    frame,
    text="💰 Total du jour : 0 FC",
    font=("Helvetica", 12, "bold"),
    bg="#f0f4f8",
    fg="#2a2a2a"
)
label_total_journalier.grid(row=7, column=2, sticky="e", padx=10)

frame.grid_rowconfigure(6, weight=1)
frame.grid_columnconfigure(1, weight=1)



# Initialisation
actualiser_table()
actualiser_total_journalier()
root.mainloop()
