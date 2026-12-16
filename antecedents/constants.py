"""Choix métier pour le module M05 Antécédents."""


# ---------------------------------------------------------------------------
# Allergie
# ---------------------------------------------------------------------------
GRAVITE_ALLERGIE_CHOICES = [
    ('legere', 'Légère'),
    ('moderee', 'Modérée'),
    ('severe', 'Sévère'),
    ('anaphylaxie', 'Anaphylaxie'),
]

STATUT_ALLERGIE_CHOICES = [
    ('actif', 'Actif'),
    ('inactif', 'Inactif'),
    ('resolu', 'Résolu'),
]

CLASSIFICATION_ALLERGIE_CHOICES = [
    ('medicamenteuse', 'Médicamenteuse'),
    ('alimentaire', 'Alimentaire'),
    ('environnementale', 'Environnementale'),
    ('contact', 'Par contact'),
    ('piqure', 'Piqûre / morsure'),
    ('autre', 'Autre'),
]

# ---------------------------------------------------------------------------
# Tares familiales (utilisées dans AntecedentFamilial.tares_familiales JSON)
# ---------------------------------------------------------------------------
TARES_FAMILIALES_CHOICES = [
    ('diabete', 'Diabète'),
    ('hypertension', 'Hypertension artérielle'),
    ('asthme', 'Asthme'),
    ('tuberculose', 'Tuberculose'),
    ('drepanocytose', 'Drépanocytose'),
    ('cardiopathie', 'Cardiopathie'),
    ('epilepsie', 'Épilepsie'),
    ('cancer', 'Cancer'),
    ('obesite', 'Obésité'),
    ('hemophilie', 'Hémophilie'),
    ('retard_mental', 'Retard mental'),
    ('maladie_mentale', 'Maladie mentale'),
    ('autre', 'Autre'),
]

