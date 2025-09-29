# ui/ajouter_ligne.py

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
import sys, os

# Import de la fonction de connexion à la base
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from db.database import connect_db

# Fonction principale pour ajouter une ligne
def ajouter_ligne():
    depart = entry_depart.get().strip().capitalize()
    destination = entry_destination.get().strip().capitalize()
    heure = combo_heure.get().strip()
    capacite = entry_capacite.get().strip()

    if not depart or not destination or not heure:
        messagebox.showerror("Erreur", "Veuillez remplir tous les champs obligatoires.")
        return

    if not capacite.isdigit():
        messagebox.showerror("Erreur", "La capacité doit être un nombre.")
        return

    if depart == destination:
        messagebox.showwarning("Avertissement", "Le point de départ et la destination ne peuvent pas être identiques.")
        return

    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO lignes (lieu_depart, destination, heure_depart, capacite)
        VALUES (?, ?, ?, ?)
    """, (depart, destination, heure, int(capacite)))
    conn.commit()
    conn.close()

    messagebox.showinfo("Succès", f"Ligne ajoutée : {depart} ➜ {destination} à {heure}")
    entry_depart.delete(0, tk.END)
    entry_destination.delete(0, tk.END)
    combo_heure.set("")
    entry_capacite.delete(0, tk.END)

# Interface
root = tk.Tk()
root.title("Ajouter une ligne de transport")
root.geometry("400x300")

tk.Label(root, text="🛫 Lieu de départ").pack()
entry_depart = tk.Entry(root)
entry_depart.pack()

tk.Label(root, text="🛬 Destination").pack()
entry_destination = tk.Entry(root)
entry_destination.pack()

tk.Label(root, text="🕐 Heure de départ").pack()
combo_heure = ttk.Combobox(root, values=[
    "05:30", "06:00", "07:30", "09:00", "12:00", "14:00", "15:00"
])
combo_heure.pack()

tk.Label(root, text="🚌 Capacité du bus").pack()
entry_capacite = tk.Entry(root)
entry_capacite.insert(0, "80")
entry_capacite.pack()

tk.Button(root, text="✅ Ajouter la ligne", command=ajouter_ligne).pack(pady=20)

root.mainloop()
