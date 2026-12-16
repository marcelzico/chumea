from django.core.exceptions import ValidationError
from django.db.models import Q


def xor_constraint(field_a: str, field_b: str, message: str = None):
    """
    Retourne une fonction de validation garantissant qu'exactement
    l'un des deux champs est renseigné (XOR logique).

    Usage :
        clean = xor_constraint('commune', 'fokontany')
        def clean(self):
            clean(self)
    """
    def _validator(instance):
        a = getattr(instance, field_a, None)
        b = getattr(instance, field_b, None)
        if bool(a) == bool(b):
            raise ValidationError(
                message or f"Exactement l'un des champs '{field_a}' ou '{field_b}' doit être renseigné."
            )
    return _validator


def q_xor(q1: Q, q2: Q) -> Q:
    """Retourne un Q représentant le XOR logique entre deux Q."""
    return (q1 & ~q2) | (~q1 & q2)
