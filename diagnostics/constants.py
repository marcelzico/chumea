"""
Constantes du module M11 — app diagnostics.
Convention socle : partagées par modèles, formulaires, vues, serializers.
Ne pas dupliquer.
"""

# ---------------------------------------------------------------------------
# Diagnostic
# ---------------------------------------------------------------------------
TYPE_DIAGNOSTIC_CHOICES = [
    ('principal', 'Principal'),
    ('secondaire', 'Secondaire'),
    ('differentiel', 'Différentiel'),
    ('retenu', 'Retenu'),
    ('infirmier', 'Infirmier'),
]

STATUT_DIAGNOSTIC_CHOICES = [
    ('presomption', 'Présomption'),
    ('confirme', 'Confirmé'),
    ('infirme', 'Infirmé'),
    ('en_attente', 'En attente'),
]
