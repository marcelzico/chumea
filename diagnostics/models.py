"""
Modèles M11 — app diagnostics (version remaniée).

Deux modèles :
- DiagnosticConsultation : lié à une Visite (+ EpisodeATU optionnel)
- DiagnosticAdmission    : lié à une Admission (+ Hospitalisation optionnelle)

Champs communs factorisés dans AbstractDiagnostic.
"""
from django.conf import settings
from django.db import models
from django.utils import timezone

from core.models import BaseModel

from . import constants


# ╔════════════════════════════════════════════════════════════╗
# ║  ABSTRACT COMMUN                                           ║
# ╚════════════════════════════════════════════════════════════╝

class AbstractDiagnostic(BaseModel):
    """Champs communs aux deux types de diagnostic."""

    patient = models.ForeignKey(
        'patients.Patient', on_delete=models.CASCADE,
        related_name='%(class)s_set', verbose_name='Patient',
    )
    observation = models.ForeignKey(
        'observations.ObservationInstance', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='%(class)s_set',
        verbose_name='Observation (M08)',
    )
    problem_libelle = models.CharField(
        max_length=255, blank=True, verbose_name='Problème (libre)',
        help_text="Utiliser si aucun problème structuré n'est disponible.",
    )
    type = models.CharField(
        max_length=32, choices=constants.TYPE_DIAGNOSTIC_CHOICES,
        default='principal', verbose_name='Type',
    )
    libelle = models.CharField(max_length=255, verbose_name='Libellé')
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

    class Meta:
        abstract = True
        ordering = ['-date_diagnostic']
        indexes = [
            models.Index(fields=['patient', '-date_diagnostic']),
            models.Index(fields=['type']),
            models.Index(fields=['code_cim']),
        ]

    def __str__(self):
        return f"{self.libelle} ({self.get_type_display()}) — {self.patient.numero_patient}"


# ╔════════════════════════════════════════════════════════════╗
# ║  DIAGNOSTIC CONSULTATION                                   ║
# ╚════════════════════════════════════════════════════════════╝

class DiagnosticConsultation(AbstractDiagnostic):
    """Diagnostic posé lors d'une consultation (externe ou ATU)."""
    visite = models.ForeignKey(
        'consultations.Visite', on_delete=models.CASCADE,
        related_name='diagnostics', verbose_name='Visite',
    )
    episode_atu = models.ForeignKey(
        'parcours.EpisodeATU', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='diagnostics_consultation',
        verbose_name='Épisode ATU (optionnel)',
    )

    class Meta(AbstractDiagnostic.Meta):
        verbose_name = 'Diagnostic (consultation)'
        verbose_name_plural = 'Diagnostics (consultation)'


# ╔════════════════════════════════════════════════════════════╗
# ║  DIAGNOSTIC ADMISSION                                      ║
# ╚════════════════════════════════════════════════════════════╝

class DiagnosticAdmission(AbstractDiagnostic):
    """Diagnostic posé lors d'une admission (admission ou hospitalisation)."""
    admission = models.ForeignKey(
        'parcours.Admission', on_delete=models.CASCADE,
        related_name='diagnostics', verbose_name='Admission',
    )
    hospitalisation = models.ForeignKey(
        'parcours.Hospitalisation', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='diagnostics',
        verbose_name='Hospitalisation (optionnelle)',
    )
    version = models.PositiveIntegerField(
        default=1, verbose_name='Version',
        help_text="Numéro d'itération du diagnostic (1, 2, 3, …)",
    )

    class Meta(AbstractDiagnostic.Meta):
        verbose_name = 'Diagnostic (admission)'
        verbose_name_plural = 'Diagnostics (admission)'
        indexes = AbstractDiagnostic.Meta.indexes + [
            models.Index(fields=['admission', '-date_diagnostic']),
        ]



