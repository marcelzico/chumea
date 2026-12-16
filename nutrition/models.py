from django.core.exceptions import ValidationError
from django.db import models

from core.models import BaseModel
from patients.models import Patient
from utilisateur.models import Utilisateur
from .constants import (
    ALLAITEMENT_CHOIX, ALIMENTATION_CONCLUSION_CHOIX,
    APPETIT_CHOICES, FREQUENCE_CHOICES,
    CONCLUSION_VACCINATION_CHOIX,
)


# ===========================================================================
# Allaitement — OneToOne avec Patient
# ===========================================================================
class Allaitement(BaseModel):
    patient = models.OneToOneField(
        Patient, on_delete=models.CASCADE, related_name='allaitement',
        verbose_name='Patient',
    )
    type_allaitement = models.CharField(
        max_length=32, choices=ALLAITEMENT_CHOIX,
        verbose_name="Type d'allaitement",
    )
    age_allaitement_maternel_exclusif = models.PositiveSmallIntegerField(
        null=True, blank=True,
        verbose_name="Âge de l'allaitement maternel exclusif (mois)",
        help_text="Peut être vide si l'enfant a moins de 6 mois.",
    )
    frequence_allaitement = models.CharField(
        max_length=16, choices=FREQUENCE_CHOICES, blank=True,
        verbose_name="Fréquence d'allaitement par jour",
    )
    age_diversification = models.PositiveSmallIntegerField(
        null=True, blank=True,
        verbose_name='Âge de diversification (mois)',
    )
    aliment_diversification = models.TextField(
        blank=True, verbose_name='Aliments de diversification',
    )
    age_sevrage = models.PositiveSmallIntegerField(
        null=True, blank=True,
        verbose_name='Âge de sevrage (mois)',
    )
    remarque = models.TextField(blank=True, verbose_name='Remarque')
    
    cree_par = models.ForeignKey(
        Utilisateur, null=True, blank=True,
        on_delete=models.SET_NULL, related_name='allaitement',
        verbose_name='Créé par',
    )

    class Meta(BaseModel.Meta):
        verbose_name = 'Allaitement'
        verbose_name_plural = 'Allaitements'
        ordering = ['patient__numero_patient']

    def __str__(self):
        return f"Allaitement — {self.patient.numero_patient}"

    def clean(self):
        super().clean()
        if (self.age_allaitement_maternel_exclusif is not None
                and self.age_allaitement_maternel_exclusif < 0):
            raise ValidationError(
                {'age_allaitement_maternel_exclusif': 'L’âge doit être ≥ 0.'}
            )


# ===========================================================================
# Alimentation — ForeignKey vers Patient (historique par consultation)
# ===========================================================================
class Alimentation(BaseModel):
    patient = models.ForeignKey(
        Patient, on_delete=models.CASCADE, related_name='alimentations',
        verbose_name='Patient',
    )
    type_alimentation = models.CharField(
        max_length=255, blank=True, verbose_name="Type d'alimentation",
    )
    aliments = models.TextField(
        blank=True, verbose_name='Aliments',
        help_text='Liste des aliments.',
    )
    description = models.TextField(
        blank=True, verbose_name="Description de l'alimentation",
    )
    frequence = models.CharField(
        max_length=16, choices=FREQUENCE_CHOICES, blank=True,
        verbose_name='Fréquence',
    )
    appetit = models.CharField(
        max_length=16, choices=APPETIT_CHOICES, blank=True,
        verbose_name='Appétit',
    )
    conclusion = models.CharField(
        max_length=16, choices=ALIMENTATION_CONCLUSION_CHOIX, blank=True,
        verbose_name='Conclusion',
    )
    cree_par = models.ForeignKey(
        Utilisateur, null=True, blank=True,
        on_delete=models.SET_NULL, related_name='alimentation',
        verbose_name='Créé par',
    )

    class Meta(BaseModel.Meta):
        verbose_name = 'Alimentation'
        verbose_name_plural = 'Alimentations'
        ordering = ['-created_at']

    def __str__(self):
        return f"Alimentation — {self.patient.numero_patient} ({self.created_at:%d/%m/%Y})"


# ===========================================================================
# VaccinationPev — OneToOne avec Patient
# ===========================================================================
class VaccinationPev(BaseModel):
    patient = models.OneToOneField(
        Patient, on_delete=models.CASCADE, related_name='vaccination_pev',
        verbose_name='Patient',
    )
    carnet_ref = models.CharField(
        max_length=255, blank=True, verbose_name='Référence du carnet',
    )
    multiple_lieu = models.BooleanField(
        default=False, verbose_name='Plusieurs lieux de vaccination',
    )
    lieu = models.TextField(
        blank=True, verbose_name='Lieu(x) de vaccination',
        help_text='Liste des lieux si "Plusieurs lieux" est coché.',
    )

    # --- Naissance ---
    bcg = models.BooleanField(
        default=False, blank=True, verbose_name='BCG',
    )
    date_bcg = models.DateField(
        null=True, blank=True, verbose_name='Date BCG',
    )
    vpo_0 = models.BooleanField(
        default=False, blank=True, verbose_name='VPO 0',
    )
    date_vpo_0 = models.DateField(
        null=True, blank=True, verbose_name='Date VPO 0',
    )

    # --- 6 semaines ---
    sem_6 = models.BooleanField(
        default=False, blank=True,
        verbose_name='DTC 1, Hep 1, Hib 1 (Pentavalent 1) ; PCV-10 1 ; Rotarix 1 ; VPO 1',
    )
    date_sem_6 = models.DateField(
        null=True, blank=True, verbose_name='Date 6 semaines',
    )

    # --- 10 semaines ---
    sem_10 = models.BooleanField(
        default=False, blank=True,
        verbose_name='DTC 2, Hep 2, Hib 2 (Pentavalent 2) ; PCV-10 2 ; Rotarix 2 ; VPO 2',
    )
    date_sem_10 = models.DateField(
        null=True, blank=True, verbose_name='Date 10 semaines',
    )

    # --- 14 semaines ---
    sem_14 = models.BooleanField(
        default=False, blank=True,
        verbose_name='DTC 3, Hep 3, Hib 3 (Pentavalent 3) ; PCV-10 3 ; Rotarix 3 ; VPO 3',
    )
    date_sem_14 = models.DateField(
        null=True, blank=True, verbose_name='Date 14 semaines',
    )

    # --- 9 mois ---
    mois_9 = models.BooleanField(
        default=False, blank=True, verbose_name='VAR 1 ; VPI 2',
    )
    date_mois_9 = models.DateField(
        null=True, blank=True, verbose_name='Date 9 mois',
    )

    # --- 15 mois ---
    mois_15 = models.BooleanField(
        default=False, blank=True, verbose_name='VAR 2',
    )
    date_mois_15 = models.DateField(
        null=True, blank=True, verbose_name='Date 15 mois',
    )

    # --- Remarque / Conclusion ---
    remarque = models.TextField(
        blank=True, verbose_name='Remarque',
        help_text='Réactions vaccinales, raison de non-vaccination, …',
    )
    conclusion = models.CharField(
        max_length=16, choices=CONCLUSION_VACCINATION_CHOIX, blank=True,
        verbose_name='Conclusion',
    )
    
    cree_par = models.ForeignKey(
        Utilisateur, null=True, blank=True,
        on_delete=models.SET_NULL, related_name='vaccination_pev',
        verbose_name='Créé par',
    )

    class Meta(BaseModel.Meta):
        verbose_name = 'Vaccination PEV'
        verbose_name_plural = 'Vaccinations PEV'
        ordering = ['patient__numero_patient']

    def __str__(self):
        return f"Vaccination PEV — {self.patient.numero_patient}"


# ===========================================================================
# VaccinationHorsPev — ForeignKey vers Patient
# ===========================================================================
class VaccinationHorsPev(BaseModel):
    patient = models.ForeignKey(
        Patient, on_delete=models.CASCADE, related_name='vaccinations_hors_pev',
        verbose_name='Patient',
    )
    reference = models.CharField(
        max_length=255, blank=True, verbose_name='Référence',
    )
    lieu = models.CharField(
        max_length=255, blank=True, verbose_name='Lieu',
    )
    date = models.DateField(
        null=True, blank=True, verbose_name='Date',
    )
    vaccin = models.CharField(
        max_length=255, verbose_name='Vaccin',
    )
    dose_recu = models.PositiveSmallIntegerField(
        default=1, verbose_name='Dose reçue',
    )
    dose_total_prevu = models.PositiveSmallIntegerField(
        default=1, verbose_name='Dose totale prévue',
    )
    indication = models.TextField(
        blank=True, verbose_name='Indication',
    )
    remarque = models.TextField(
        blank=True, verbose_name='Remarque',
    )
    cree_par = models.ForeignKey(
        Utilisateur, null=True, blank=True,
        on_delete=models.SET_NULL, related_name='vaccinations_hors_pev_creees',
        verbose_name='Créé par',
    )

    class Meta(BaseModel.Meta):
        verbose_name = 'Vaccination hors PEV'
        verbose_name_plural = 'Vaccinations hors PEV'
        ordering = ['patient__numero_patient', '-date', '-created_at']

    def __str__(self):
        return f"{self.patient.numero_patient} — {self.vaccin} (dose {self.dose_recu})"

    def clean(self):
        super().clean()
        if self.dose_recu < 1:
            raise ValidationError({'dose_recu': 'La dose reçue doit être ≥ 1.'})
        if self.dose_total_prevu and self.dose_recu > self.dose_total_prevu:
            raise ValidationError(
                {'dose_recu': 'La dose reçue ne peut excéder la dose totale prévue.'}
            )


