"""
Constantes du module M12 consultations.

Convention socle : partagées par modèles, formulaires, vues, serializers.
Ne pas dupliquer.
"""

# ---------------------------------------------------------------------------
# Visite
# ---------------------------------------------------------------------------
STATUT_VISITE_CHOICES = [
    ('en_cours', 'En cours'),
    ('terminee', 'Terminée'),
    ('annulee', 'Annulée'),
]

TYPE_VISITE_CHOICES = [
    ('consultation_externe', 'Consultation externe'),
    ('suivi', 'Suivi'),
    ('urgence', 'Urgence'),
    ('controle', 'Contrôle'),
    ('autre', 'Autre'),
]

DECISION_VISITE_CHOICES = [
    ('retour_domicile', 'Retour à domicile'),
    ('hospitalisation', 'Hospitalisation'),
    ('transfert', 'Transfert'),
    ('consultation_specialisee', 'Consultation spécialisée'),
    ('sortie_contre_avis', 'Sortie contre avis médical'),
]

# ---------------------------------------------------------------------------
# Suivi post-hospitalisation
# ---------------------------------------------------------------------------
STATUT_SUIVI_CHOICES = [
    ('planifie', 'Planifié'),
    ('realise', 'Réalisé'),
    ('annule', 'Annulé'),
]

TYPE_SUIVI_CHOICES = [
    ('consultation', 'Consultation'),
    ('visite_domicile', 'Visite à domicile'),
    ('telephone', 'Suivi téléphonique'),
    ('controle', 'Contrôle'),
]

