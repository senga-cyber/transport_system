# utils/chemin.py

import os
import sys

def chemin_absolu(relatif):
    """
    Retourne un chemin absolu compatible avec PyInstaller (avec .exe ou en dev).
    """
    try:
        # Lorsqu'on utilise l'exécutable généré avec PyInstaller
        base_path = sys._MEIPASS
    except AttributeError:
        # Lors du développement normal (en mode .py)
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relatif)
