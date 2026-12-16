from django.db import models

from core.models import BaseModel
from utilisateur.models import Profil
from referentiels.models import Module, Action
from .constants import PORTEE_CHOICES


class DroitAcces(BaseModel):
    profil = models.ForeignKey(
        Profil, on_delete=models.CASCADE, related_name='droits',
        verbose_name='Profil',
    )
    module = models.ForeignKey(
        Module, on_delete=models.CASCADE, related_name='droits',
        verbose_name='Module',
    )
    action = models.ForeignKey(
        Action, on_delete=models.CASCADE, related_name='droits',
        verbose_name='Action',
    )
    autorise = models.BooleanField(default=False, verbose_name='Autorisé')
    portee = models.CharField(
        max_length=16, choices=PORTEE_CHOICES, default='propre',
        verbose_name='Portée',
    )

    class Meta(BaseModel.Meta):
        verbose_name = "Droit d'accès"
        verbose_name_plural = "Droits d'accès"
        constraints = [
            models.UniqueConstraint(
                fields=['profil', 'module', 'action'],
                name='unique_droit_par_profil_module_action',
            )
        ]

    def __str__(self):
        etat = 'autorisé' if self.autorise else 'refusé'
        return f"{self.profil.libelle} / {self.module.code} / {self.action.code} : {etat} ({self.portee})"


