"""
Modèles M12 — app consultations.

Dépendances externes (nullables + lazy string) :
- patients.Patient (M04, socle)
- observations.ObservationInstance (M08, nullable)
- parcours.Hospitalisation (M10, nullable)
- diagnostics.Diagnostic (M11, nullable)
- actes.Prescription (M11, nullable)
"""
from django.conf import settings
from django.db import models
from django.utils import timezone

from core.models import BaseModel

from . import constants


# ╔════════════════════════════════════════════════════════════╗
# ║  VISITE                                                    ║
# ╚════════════════════════════════════════════════════════════╝

class Visite(BaseModel):
    patient = models.ForeignKey(
        'patients.Patient', on_delete=models.CASCADE,
        related_name='visites', verbose_name='Patient',
    )
    id_medecin = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+', verbose_name='Médecin',
    )
    type_visite = models.CharField(
        max_length=32, choices=constants.TYPE_VISITE_CHOICES,
        default='consultation_externe', verbose_name='Type de visite',
    )
    date = models.DateField(default=timezone.localdate, verbose_name='Date')
    heure_debut = models.TimeField(null=True, blank=True, verbose_name='Heure de début')
    heure_fin = models.TimeField(null=True, blank=True, verbose_name='Heure de fin')
    statut = models.CharField(
        max_length=32, choices=constants.STATUT_VISITE_CHOICES,
        default='en_cours', verbose_name='Statut',
    )
    raison = models.TextField(blank=True, verbose_name='Raison')
    deroulement = models.TextField(blank=True, verbose_name='Déroulement')
    conclusion = models.TextField(blank=True, verbose_name='Conclusion')
    decision = models.CharField(
        max_length=32, choices=constants.DECISION_VISITE_CHOICES,
        blank=True, verbose_name='Décision',
    )
    observation_medicale = models.ForeignKey(
        'observations.ObservationInstance', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='visites',
        verbose_name='Observation médicale',
    )
    diagnostic = models.ForeignKey(
        'diagnostics.Diagnostic', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='visites',
        verbose_name='Diagnostic',
    )
    prescription = models.ForeignKey(
        'actes.Prescription', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='visites',
        verbose_name='Prescription',
    )

    class Meta(BaseModel.Meta):
        verbose_name = 'Visite'
        verbose_name_plural = 'Visites'
        ordering = ['-date', '-heure_debut']
        indexes = [
            models.Index(fields=['patient', '-date']),
            models.Index(fields=['statut']),
            models.Index(fields=['type_visite']),
        ]

    def __str__(self):
        return f"Visite {self.date:%Y-%m-%d} — {self.patient.numero_patient}"

    def clore(self, conclusion='', decision=''):
        """Clôture la visite : statut=terminee, heure_fin, conclusion, decision."""
        if self.statut == 'terminee':
            return
        self.statut = 'terminee'
        self.heure_fin = timezone.localtime().time()
        if conclusion:
            self.conclusion = conclusion
        if decision:
            self.decision = decision
        self.save(update_fields=[
            'statut', 'heure_fin', 'conclusion', 'decision', 'updated_at',
        ])


# ╔════════════════════════════════════════════════════════════╗
# ║  SUIVI POST-HOSPITALISATION                                ║
# ╚════════════════════════════════════════════════════════════╝

class SuiviPostHospitalisation(BaseModel):
    patient = models.ForeignKey(
        'patients.Patient', on_delete=models.CASCADE,
        related_name='suivis_post_hospitalisation', verbose_name='Patient',
    )
    hospitalisation = models.ForeignKey(
        'parcours.Hospitalisation', on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='suivis_post_hospitalisation',
        verbose_name='Hospitalisation',
    )
    date_heure = models.DateTimeField(
        default=timezone.now, verbose_name='Date et heure',
    )
    type_suivi = models.CharField(
        max_length=32, choices=constants.TYPE_SUIVI_CHOICES,
        default='consultation', verbose_name='Type de suivi',
    )
    motif = models.TextField(blank=True, verbose_name='Motif')
    observation_medicale = models.ForeignKey(
        'observations.ObservationInstance', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='suivis_post_hospitalisation',
        verbose_name='Observation médicale',
    )
    id_professionnel = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+', verbose_name='Professionnel',
    )
    statut = models.CharField(
        max_length=32, choices=constants.STATUT_SUIVI_CHOICES,
        default='planifie', verbose_name='Statut',
    )

    class Meta(BaseModel.Meta):
        verbose_name = 'Suivi post-hospitalisation'
        verbose_name_plural = 'Suivis post-hospitalisation'
        ordering = ['-date_heure']
        indexes = [
            models.Index(fields=['patient', '-date_heure']),
            models.Index(fields=['statut']),
        ]

    def __str__(self):
        return f"Suivi {self.get_type_suivi_display()} — {self.patient.numero_patient} ({self.date_heure:%Y-%m-%d})"

    def realiser(self):
        if self.statut == 'realise':
            return
        self.statut = 'realise'
        self.save(update_fields=['statut', 'updated_at'])

    def annuler(self):
        if self.statut == 'annule':
            return
        self.statut = 'annule'
        self.save(update_fields=['statut', 'updated_at'])
    
    