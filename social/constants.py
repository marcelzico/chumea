"""Constantes métier pour l'app social."""

EDUCATION_CHOICES = [
    ('aucune', 'Aucune'),
    ('primaire', 'Primaire'),
    ('college', 'Collège'),
    ('lycee', 'Lycée'),
    ('superieur', 'Supérieur'),
    ('non_precise', 'Non précisé'),
]

STATUT_MARITAL_CHOICES = [
    ('celibataire', 'Célibataire'),
    ('marie', 'Marié(e)'),
    ('concubin', 'Concubin(e)'),
    ('divorce', 'Divorcé(e)'),
    ('veuf', 'Veuf(ve)'),
    ('non_precise', 'Non précisé'),
]

TYPE_MAISON_CHOICES = [
    ('beton', 'Béton / Dur'),
    ('brique_entier', 'Brique en entier'),
    ('semi_dur', 'Semi-dur'),
    ('bois', 'Bois / Tôle'),
    ('bidonville', 'Bidonville'),
    ('autre', 'Autre'),
]

EAU_CHOICES = [
    ('robinet', 'Robinet'),
    ('borne', 'Borne-fontaine (paompy tany)'),
    ('puits', 'Puits'),
    ('riviere', 'Rivière / Mare'),
    ('pluie', 'Eau de pluie'),
    ('autre', 'Autre'),
]

TYPE_TOILETTE_CHOICES = [
    ('wc_chasse', 'WC avec chasse'),
    ('wc_latrine', 'Latrine'),
    ('fosse', 'Fosse'),
    ('nature', 'En pleine nature'),
    ('autre', 'Autre'),
]

ECLAIRAGE_CHOICES = [
    ('electricite', 'Électricité (JIR)'),
    ('solaire', 'Solaire'),
    ('petrole', 'Pétrole / Lampe'),
    ('bougie', 'Bougie'),
    ('aucun', 'Aucun'),
]

COMBUSTIBLE_CHOICES = [
    ('gaz', 'Gaz'),
    ('electricite', 'Électricité'),
    ('charbon', 'Charbon'),
    ('bois', 'Bois'),
    ('petrole', 'Pétrole'),
    ('autre', 'Autre'),
]

NIVEAU_SOCIAL_CHOICES = [
    ('faible', 'Faible'),
    ('moyen', 'Moyen'),
    ('eleve', 'Élevé'),
    ('non_precise', 'Non précisé'),
]

