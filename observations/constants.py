"""
Constantes du module M08 observations.

Convention socle : ces constantes sont partagées par les abstracts,
les modèles, les formulaires et les vues. Ne pas dupliquer.
"""

# ---------------------------------------------------------------------------
# Instances
# ---------------------------------------------------------------------------
STATUT_CHOICES = [
    ("en_cours", "En cours"),
    ("termine", "Terminé"),
    ("valide", "Validé"),
]

PRESENT_CHOICES = [
    ("present", "Présent"),
    ("absent", "Absent"),
    ("non_evalue", "Non évalué"),
]

TYPE_VALEUR_CHOICES = [
    ("texte", "Texte"),
    ("nombre", "Nombre"),
    ("choix", "Choix unique"),
    ("echelle", "Échelle"),
]

# ---------------------------------------------------------------------------
# Templates / Gabarits
# ---------------------------------------------------------------------------
APPAREIL_CHOICES = [
    ("digestif", "Digestif"),
    ("respiratoire", "Respiratoire"),
    ("cardiovasculaire", "Cardiovasculaire"),
    ("neurologique", "Neurologique"),
    ("urinaire", "Urinaire"),
    ("autre", "Autre"),
]

TEMPS_CHOICES = [
    ("inspection", "Inspection"),
    ("palpation", "Palpation"),
    ("percussion", "Percussion"),
    ("auscultation", "Auscultation"),
]

TYPE_TEMPLATE_CHOICES = [
    ("initial", "Observation initiale"),
    ("evolution", "Évolution"),
]

CATEGORIE_CHOICES = [
    ("cardiologie", "Cardiologie"),
    ("pediatrie", "Pédiatrie"),
    ("digestif", "Digestif"),
    ("respiratoire", "Respiratoire"),
    ("neurologie", "Neurologie"),
    ("orl", "ORL"),
    ("urinaire", "Urinaire"),
    ("general", "Général"),
    ("autre", "Autre"),
]

# ---------------------------------------------------------------------------
# Configuration M10 (parcours.Admission / parcours.Hospitalisation)
# ---------------------------------------------------------------------------
# Nom du champ de décision sur parcours.Admission (M10).
# Valeur par défaut retenue pour M08 ; à ajuster si M10 expose un autre nom.
CHAMP_DECISION_ADMISSION = "type_admission"

# Valeur du champ ci-dessus qui déclenche une hospitalisation.
DECISION_HOSPITALISATION = "hospitalisation"