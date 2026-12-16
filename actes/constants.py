"""
Constantes du module M11 — app actes.
Convention socle : partagées par modèles, formulaires, vues, serializers.
Ne pas dupliquer.
"""

# ---------------------------------------------------------------------------
# Prescription
# ---------------------------------------------------------------------------
TYPE_PRESCRIPTION_CHOICES = [
    ('medicament', 'Médicament'),
    ('perfusion', 'Perfusion'),
    ('soin', 'Soin'),
    ('regime', 'Régime'),
    ('surveillance', 'Surveillance'),
]

TYPE_AJUSTEMENT_CHOICES = [
    ('initial', 'Initiale'),
    ('ajout', 'Ajout'),
    ('modification', 'Modification'),
    ('arret', 'Arrêt'),
    ('remplacement', 'Remplacement'),
]

# ---------------------------------------------------------------------------
# PrescriptionItem
# ---------------------------------------------------------------------------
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

# ---------------------------------------------------------------------------
# ExamenPrescription
# ---------------------------------------------------------------------------
STATUT_EXAMEN_CHOICES = [
    ('prescrit', 'Prescrit'),
    ('en_cours', 'En cours'),
    ('realise', 'Réalisé'),
    ('valide', 'Validé'),
    ('annule', 'Annulé'),
]

TYPE_EXAMEN_CHOICES = [
    ('biologie', 'Biologie'),
    ('imagerie', 'Imagerie'),
    ('microbiologie', 'Microbiologie'),
    ('anatomopathologie', 'Anatomopathologie'),
    ('exploration', 'Exploration fonctionnelle'),
    ('autre', 'Autre'),
]
