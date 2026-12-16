"""
Constantes du module M10 parcours — version remaniée.
"""

# ---------------------------------------------------------------------------
# Épisode ATU
# ---------------------------------------------------------------------------
MODE_ARRIVEE_CHOICES = [
    ('spontane', 'Spontané'),
    ('ambulance', 'Ambulance'),
    ('refere', 'Référé'),
    ('transfert', 'Transfert'),
    ('naissance', 'Naissance sur place'),
]

TRIAGE_CHOICES = [
    ('rouge', 'Rouge — Urgence vitale'),
    ('orange', 'Orange — Urgent'),
    ('jaune', 'Jaune — Semi-urgent'),
    ('vert', 'Vert — Non urgent'),
    ('non_evalue', 'Non évalué'),
]

STATUT_EPISODE_CHOICES = [
    ('en_cours', 'En cours'),
    ('cloture', 'Clôturé'),
    ('transfere', 'Transféré'),
    ('sorti', 'Sorti'),
]

DECISION_CHOICES = [
    ('retour_domicile', 'Retour à domicile'),
    ('hospitalisation', 'Hospitalisation'),
    ('transfert', 'Transfert'),
    ('bloc', 'Bloc opératoire'),
    ('consultation_externe', 'Consultation externe'),
    ('deces', 'Décès'),
    ('fuite', 'Fuite'),
    ('autre', 'Autre'),
]

# ---------------------------------------------------------------------------
# Admission
# ---------------------------------------------------------------------------
TYPE_ADMISSION_CHOICES = [
    ('atu', 'ATU'),
    ('hospitalisation', 'Hospitalisation'),   # utilisé par M08 — ne pas retirer
    ('transfert', 'Transfert'),
]

STATUT_ADMISSION_CHOICES = [
    ('brouillon', 'Brouillon'),
    ('en_attente', 'En attente de validation'),
    ('valide', 'Validé'),
    ('annule', 'Annulé'),
]

# ---------------------------------------------------------------------------
# Mouvement patient
# ---------------------------------------------------------------------------
TYPE_MOUVEMENT_CHOICES = [
    ('admission', 'Admission'),
    ('transfert_service', 'Transfert de service'),
    ('transfert_chambre', 'Transfert de chambre'),
    ('transfert_lit', 'Transfert de lit'),
    ('sortie', 'Sortie'),
    ('deces', 'Décès'),
]

# ---------------------------------------------------------------------------
# Sortie
# ---------------------------------------------------------------------------
TYPE_SORTIE_CHOICES = [
    ('guerison', 'Guérison'),
    ('amelioration', 'Amélioration'),
    ('transfert', 'Transfert'),
    ('evacuation', 'Évacuation'),
    ('deces', 'Décès'),
    ('contre_avis', 'Sortie contre avis médical'),
    ('fuite', 'Fuite'),
]

# ---------------------------------------------------------------------------
# Décès
# ---------------------------------------------------------------------------
CAUSE_DECES_CHOICES = [
    ('naturelle', 'Naturelle'),
    ('accidentelle', 'Accidentelle'),
    ('violente', 'Violente'),
    ('indeterminee', 'Indéterminée'),
]

MANOEUVRE_REANIMATION_CHOICES = [
    ('rcp', 'RCP (compressions thoraciques)'),
    ('ventilation', 'Ventilation artificielle'),
    ('intubation', 'Intubation'),
    ('defibrillation', 'Défibrillation'),
    ('adrenaline', 'Adrénaline'),
    ('amine', 'Amines vasopressives'),
    ('perfusion', 'Perfusion de remplissage'),
    ('autre', 'Autre'),
]

