import qrcode
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm
import os
import tempfile
import platform


# Fonction principale pour générer le ticket PDF
def generer_ticket_pdf(nom, depart, destination, heure, date, siege, ticket_id, filename=None):
    from utils.chemin import chemin_absolu

    dossier = chemin_absolu("tickets")
    qr_path = os.path.join(dossier, f"qr_{ticket_id}.png")
    if not os.path.exists(dossier):
        os.makedirs(dossier)

    if not filename:
        filename = os.path.join(dossier, f"ticket_{ticket_id}.pdf")

    # Génération QR code
    qr = qrcode.make(ticket_id)
    qr_path = os.path.join(dossier, f"qr_{ticket_id}.png")
    qr.save(qr_path)

    # Dimensions du ticket en cm
    largeur = 16 * cm
    hauteur = 8 * cm

    c = canvas.Canvas(filename, pagesize=(largeur, hauteur))

    # QR code à gauche
    c.drawImage(qr_path, 1 * cm, hauteur - 6.5 * cm, width=4.5 * cm, height=4.5 * cm)
    c.setFont("Helvetica", 8)
    c.drawString(1 * cm, hauteur - 7 * cm, f"ID: {ticket_id}")

    # Infos passager au centre
    x = 6 * cm
    y = hauteur - 1.5 * cm
    c.setFont("Helvetica-Bold", 11)
    c.drawString(x, y, f"PASSAGER: {nom}")
    y -= 1 * cm
    c.setFont("Helvetica", 10)
    c.drawString(x, y, f"DE: {depart}")
    y -= 0.7 * cm
    c.drawString(x, y, f"À: {destination}")
    y -= 0.7 * cm
    c.drawString(x, y, f"DATE: {date}")
    y -= 0.7 * cm
    c.drawString(x, y, f"HEURE: {heure}")
    y -= 0.7 * cm
    c.drawString(x, y, f"SIEGE: {siege}")

    # Infos agence à droite
    x2 = 12.2 * cm
    y2 = hauteur - 1.5 * cm
    c.setFont("Helvetica-Bold", 10)
    c.drawString(x2, y2, "LUMIÈRE TRANS")
    c.setFont("Helvetica", 8)
    y2 -= 0.5 * cm
    c.drawString(x2, y2, "ID.NAT: A123456789")
    y2 -= 0.4 * cm
    c.drawString(x2, y2, "NRC: 01/KWZ/2025")
    y2 -= 0.4 * cm
    c.drawString(x2, y2, "Merci pour votre confiance.")
    y2 -= 0.4 * cm
    c.drawString(x2, y2, "Présentez ce ticket avant de monter.")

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

    # Envoie à l'impression selon le système
    if platform.system() == "Windows":
        os.startfile(temp_path, "print")
    elif platform.system() == "Darwin":  # macOS
        os.system(f"lpr {temp_path}")
    else:
        os.system(f"lp {temp_path}")
