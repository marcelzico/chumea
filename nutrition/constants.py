"""
Constantes du module M06 — Nutrition, Allaitement & Vaccination.
Aucune dépendance au socle : ce fichier est autonome.
"""

# ===========================================================================
# ALLAITEMENT
# ===========================================================================
ALLAITEMENT_CHOIX = [
    ('maternel_exclusif', 'Allaitement maternel exclusif'),
    ('mixte', 'Allaitement mixte'),
    ('artificiel', 'Allaitement artificiel'),
]

# ===========================================================================
# ALIMENTATION
# ===========================================================================
ALIMENTATION_CONCLUSION_CHOIX = [
    ('hypocalorique', 'Hypocalorique'),
    ('normocalorique', 'Normocalorique'),
    ('hypercalorique', 'Hypercalorique'),
]

APPETIT_CHOICES = [
    ('normal', 'Normal'),
    ('diminue', 'Diminué'),
    ('augmente', 'Augmenté'),
    ('absent', 'Absent (anorexie)'),
]

FREQUENCE_CHOICES = [
    ('1_2', '1 à 2 fois / jour'),
    ('3_4', '3 à 4 fois / jour'),
    ('5_6', '5 à 6 fois / jour'),
    ('7_plus', '7 fois et plus / jour'),
    ('variable', 'Variable'),
]

# ===========================================================================
# VACCINATION PEV
# ===========================================================================
CONCLUSION_VACCINATION_CHOIX = [
    ('correcte', 'Correcte'),
    ('incorrecte', 'Incorrecte'),
    ('complete', 'Complète'),
    ('non_vaccinee', 'Non vaccinée'),
]

# ===========================================================================
# VACCINATION HORS PEV
# ===========================================================================
# (aucune constante de choix pour l'instant — champs libres)
