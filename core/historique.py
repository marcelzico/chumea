"""
Système d'historique minimaliste et réutilisable.
Chaque modèle métier peut hériter de HistoriqueBase pour tracer
les changements d'état (qui, quand, quoi, valeurs avant/après).
"""
from django.conf import settings
from django.db import models

from .models import UUIDPrimaryKeyModel, TimeStampedModel


class HistoriqueBase(UUIDPrimaryKeyModel, TimeStampedModel):
    """Trace générique de changement, à hériter dans chaque app métier."""

    utilisateur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='+',
        verbose_name='Utilisateur',
    )
    action = models.CharField(max_length=64, verbose_name='Action')
    champ = models.CharField(max_length=128, blank=True, verbose_name='Champ')
    ancienne_valeur = models.TextField(blank=True, verbose_name='Ancienne valeur')
    nouvelle_valeur = models.TextField(blank=True, verbose_name='Nouvelle valeur')
    motif = models.TextField(blank=True, verbose_name='Motif')

    class Meta:
        abstract = True
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.action} sur {self.champ} ({self.created_at:%Y-%m-%d %H:%M})"
    
