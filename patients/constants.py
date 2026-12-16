GENRE_CHOICES = [
    ('M', 'Masculin'),
    ('F', 'Féminin'),
    ('I', 'Indéterminé'),
]

CONTACT_CHOIX = [
    ('pere', 'Père'),
    ('mere', 'Mère'),
    ('tuteur', 'Tuteur'),
    ('conjoint', 'Conjoint(e)'),
    ('enfant', 'Enfant'),
    ('frere_soeur', 'Frère/Sœur'),
    ('ami', 'Ami(e)'),
    ('autre', 'Autre'),
]

QUALITE_CHOICES = [
    ('parent', 'Parent'),
    ('tuteur_legal', 'Tuteur légal'),
    ('representant', 'Représentant'),
    ('accompagnant', 'Accompagnant'),
]

GROUPE_SANGUIN_CHOICES = [
    ('A+', 'A+'), ('A-', 'A-'),
    ('B+', 'B+'), ('B-', 'B-'),
    ('AB+', 'AB+'), ('AB-', 'AB-'),
    ('O+', 'O+'), ('O-', 'O-'),
    ('inconnu', 'Inconnu'),
]

CONTEXTE_DOCUMENT_CHOICES = [
    ('admission', 'Admission'),
    ('consultation', 'Consultation'),
    ('hospitalisation', 'Hospitalisation'),
    ('laboratoire', 'Laboratoire'),
    ('imagerie', 'Imagerie'),
    ('chirurgie', 'Chirurgie'),
    ('autre', 'Autre'),
]

STATUT_DOCUMENT_CHOICES = [
    ('brouillon', 'Brouillon'),
    ('valide', 'Validé'),
    ('archive', 'Archivé'),
]

