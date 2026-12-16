"""
Modèles M11 — app diagnostics.

Dépendances externes (nullables + lazy string) :
- patients.Patient (M04, socle)
- observations.ObservationInstance (M08, nullable)
"""
from django.conf import settings
from django.db import models
from django.utils import timezone

from core.models import BaseModel

from . import constants


class Diagnostic(BaseModel):
    patient = models.ForeignKey(
        'patients.Patient', on_delete=models.CASCADE,
        related_name='diagnostics', verbose_name='Patient',
    )
    observation = models.ForeignKey(
        'observations.ObservationInstance',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='diagnostics',
        verbose_name='Observation',
    )
    probleme = models.TextField(verbose_name="Problème ou motif de consultation", blank=True, null=True)
    diagnostic = models.TextField(verbose_name='Diagnostic', help_text="Un diagnostic à la fois.")
    
    type = models.CharField(
        max_length=32, choices=constants.TYPE_DIAGNOSTIC_CHOICES,
        default='principal', verbose_name='Type',
    )
    code_cim = models.CharField(
        max_length=32, blank=True, db_index=True, verbose_name='Code CIM',
    )
    date_diagnostic = models.DateTimeField(
        default=timezone.now, verbose_name='Date du diagnostic',
    )
    id_auteur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+', verbose_name='Auteur',
    )
    statut = models.CharField(
        max_length=32, choices=constants.STATUT_DIAGNOSTIC_CHOICES,
        default='presomption', verbose_name='Statut',
    )

    class Meta(BaseModel.Meta):
        verbose_name = 'Diagnostic'
        verbose_name_plural = 'Diagnostics'
        ordering = ['-date_diagnostic']
        indexes = [
            models.Index(fields=['patient', '-date_diagnostic']),
            models.Index(fields=['type']),
            models.Index(fields=['code_cim']),
        ]

    def __str__(self):
        return f"{self.diagnostic} ({self.get_type_display()}) — {self.patient.numero_patient}"


        