import qrcode
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm
import os
import tempfile
import platform


# Fonction principale pour générer le ticket PDF
def generer_ticket_pdf(nom, depart, destination, heure, date, siege, ticket_id, filename=None):
    from utils.chemin import chemin_absolu

    # Dossier où les tickets PDF seront générés
    dossier = chemin_absolu("tickets")
    if not os.path.exists(dossier):
        os.makedirs(dossier)

    if not filename:
        filename = os.path.join(dossier, f"ticket_{ticket_id}.pdf")

    # Génération du QR code temporaire
    qr_path = os.path.join(dossier, f"qr_{ticket_id}.png")
    qr = qrcode.make(ticket_id)
    qr.save(qr_path)

    # Dimensions du ticket (Portrait : 9 cm largeur × 12 cm hauteur)
    largeur = 9 * cm
    hauteur = 12 * cm
    c = canvas.Canvas(filename, pagesize=(largeur, hauteur))

    # ===============================
    # Logo + Titre Agence
    # ===============================
    logo_path = chemin_absolu(os.path.join("assets", "logo.png"))
    try:
        c.drawImage(logo_path, 0.5 * cm, hauteur - 3 * cm, width=2.5 * cm, height=2.5 * cm)
    except:
        print(f"⚠️ Logo introuvable : {logo_path}")

    # Titre centré
    c.setFont("Helvetica-Bold", 11)
    c.drawCentredString(largeur / 2, hauteur - 0.8 * cm, "LUMIÈRE TRANS – TICKET DE TRANSPORT")

    # Coordonnées Agence (à droite du logo)
    c.setFont("Helvetica", 7)
    c.drawString(3.2 * cm, hauteur - 1.2 * cm, "123-456-7890")
    c.drawString(3.2 * cm, hauteur - 1.7 * cm, "hello@reallygreatsite.com")
    c.drawString(3.2 * cm, hauteur - 2.2 * cm, "123 Anywhere St., Any City, ST 12345")

    # ===============================
    # Ligne de séparation après en-tête
    # ===============================
    c.setLineWidth(0.5)
    c.line(0.5 * cm, hauteur - 3.3 * cm, largeur - 0.5 * cm, hauteur - 3.3 * cm)

    # ===============================
    # QR Code
    # ===============================
    c.drawImage(qr_path, largeur - 4.5 * cm, hauteur - 6.5 * cm, width=3.5 * cm, height=3.5 * cm)

    # ===============================
    # Infos passager (version tableau aligné avec encadré)
    # ===============================
    x_label = 0.7 * cm   # Position des libellés
    x_value = 3.5 * cm   # Position des valeurs
    y = hauteur - 4.2 * cm

    infos = [
        ("NOM", nom),
        ("DATE", date),
        ("HEURE", heure),
        ("DÉPART", depart),
        ("DESTINATION", destination),
        ("SIÈGE", siege),
        ("ID BILLET", ticket_id),
    ]

    # Dessiner l'encadré autour des infos
    top_box = y + 0.5 * cm
    bottom_box = y - (len(infos) * 0.6 * cm) - 0.3 * cm
    c.setLineWidth(0.7)
    c.rect(0.5 * cm, bottom_box, largeur - 1 * cm, top_box - bottom_box)

    # Remplir les infos
    for label, value in infos:
        c.setFont("Helvetica-Bold", 9)
        c.drawString(x_label, y, f"{label} :")
        c.setFont("Helvetica", 9)
        c.drawString(x_value, y, str(value))
        y -= 0.6 * cm

    # ===============================
    # Ligne de séparation avant conditions
    # ===============================
    c.setLineWidth(0.5)
    c.line(0.5 * cm, 3.8 * cm, largeur - 0.5 * cm, 3.8 * cm)

    # ===============================
    # Pied de page (conditions)
    # ===============================
    conditions = [
        "• Ce billet est à présenter avant de monter dans le bus",
        "• L’agence décline toute responsabilité sans billet",
        "• Le billet est invalide après utilisation",
        "• Ce ticket est valable uniquement pour le voyage indiqué",
        "• Arrivez 30 min avant l’embarquement"
    ]

    c.setFont("Helvetica", 7)
    y = 3.2 * cm
    for note in conditions:
        c.drawString(0.7 * cm, y, note)
        y -= 0.45 * cm

    # Finaliser le PDF
    c.showPage()
    c.save()

    # Supprimer QR temporaire
    os.remove(qr_path)
    print(f"✅ Ticket généré : {filename}")
    return filename


# Fonction pour imprimer directement un ticket en PDF temporaire
def imprimer_pdf_temporaire(nom, depart, destination, heure, date, siege, ticket_id):
    temp_path = os.path.join(tempfile.gettempdir(), f"{ticket_id}.pdf")
    generer_ticket_pdf(nom, depart, destination, heure, date, siege, ticket_id, filename=temp_path)

    if platform.system() == "Windows":
        os.startfile(temp_path, "print")
    elif platform.system() == "Darwin":  # macOS
        os.system(f"lpr {temp_path}")
    else:
        os.system(f"lp {temp_path}")
