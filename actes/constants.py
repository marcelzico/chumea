"""
Constantes du module M11 — app actes (version remaniée).
"""

# ---------------------------------------------------------------------------
# Examens
# ---------------------------------------------------------------------------
TYPE_EXAMEN_CHOICES = [
    ('biologie', 'Biologie'),
    ('imagerie', 'Imagerie'),
    ('microbiologie', 'Microbiologie'),
    ('anatomopathologie', 'Anatomopathologie'),
    ('exploration', 'Exploration fonctionnelle'),
]

STATUT_EXAMEN_CHOICES = [
    ('prescrit', 'Prescrit'),
    ('en_cours', 'En cours'),
    ('realise', 'Réalisé'),
    ('valide', 'Validé'),
    ('annule', 'Annulé'),
]

TYPE_PRELEVEMENT_CHOICES = [
    ('sanguin', 'Prélèvement sanguin'),
    ('urinaire', 'Prélèvement urinaire'),
    ('biopsie', 'Biopsie'),
    ('ponction', 'Ponction'),
    ('ecouvillonnage', 'Écouvillonnage'),
    ('autre', 'Autre'),
]

INTERPRETATION_CHOICES = [
    ('normal', 'Normal'),
    ('anormal_bas', 'Anormal (bas)'),
    ('anormal_haut', 'Anormal (haut)'),
    ('indetermine', 'Indéterminé'),
    ('non_applicable', 'Non applicable'),
]

# ---------------------------------------------------------------------------
# Traitement — Prescription
# ---------------------------------------------------------------------------
TYPE_AJUSTEMENT_CHOICES = [
    ('initial', 'Initial'),
    ('ajout', 'Ajout'),
    ('modification', 'Modification'),
    ('arret', 'Arrêt'),
    ('remplacement', 'Remplacement'),
]

TYPE_PRESCRIPTION_CHOICES = [
    ('medicament', 'Médicament'),
    ('perfusion', 'Perfusion'),
    ('soin', 'Soin'),
    ('regime', 'Régime'),
    ('surveillance', 'Surveillance'),
]

FORME_GALENIQUE_CHOICES = [
    ('comprime', 'Comprimé'),
    ('gelule', 'Gélule'),
    ('sirop', 'Sirop'),
    ('suspension', 'Suspension'),
    ('injectable', 'Injectable'),
    ('pommade', 'Pommade'),
    ('creme', 'Crème'),
    ('collyre', 'Collyre'),
    ('suppositoire', 'Suppositoire'),
    ('autre', 'Autre'),
]

ADMINISTRATION_ROUTE_CHOICES = [
    ('orale', 'Orale'),
    ('iv', 'Intraveineuse'),
    ('im', 'Intramusculaire'),
    ('sc', 'Sous-cutanée'),
    ('rectale', 'Rectale'),
    ('topique', 'Topique'),
    ('oculaire', 'Oculaire'),
    ('nasale', 'Nasale'),
    ('inhalation', 'Inhalation'),
    ('autre', 'Autre'),
]

FREQUENCE_CODE_CHOICES = [
    ('1x/j', '1 fois par jour'),
    ('2x/j', '2 fois par jour'),
    ('3x/j', '3 fois par jour'),
    ('4x/j', '4 fois par jour'),
    ('toutes_4h', 'Toutes les 4 heures'),
    ('toutes_6h', 'Toutes les 6 heures'),
    ('toutes_8h', 'Toutes les 8 heures'),
    ('toutes_12h', 'Toutes les 12 heures'),
    ('1x/sem', '1 fois par semaine'),
    ('autre', 'Autre'),
]

# ---------------------------------------------------------------------------
# Traitement — Template
# ---------------------------------------------------------------------------
CATEGORIE_PROTOCOLE_CHOICES = [
    ('paludisme', 'Paludisme'),
    ('douleur', 'Douleur'),
    ('antibiotique', 'Antibiotique'),
    ('anemie', 'Anémie'),
    ('perfusion', 'Perfusion'),
    ('soin', 'Soin'),
    ('general', 'Général'),
    ('autre', 'Autre'),
]

# ---------------------------------------------------------------------------
# Suivi de traitement
# ---------------------------------------------------------------------------
TYPE_SUIVI_CHOICES = [
    ('prise_orale', 'Prise orale'),
    ('injection', 'Injection'),
    ('perfusion', 'Perfusion'),
    ('topique', 'Application topique'),
    ('autre', 'Autre'),
]

