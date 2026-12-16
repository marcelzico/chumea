"""
Modèles du module M05 — Antécédents.

Dépendances : core.BaseModel, patients.Patient.
"""
from django.conf import settings
from django.db import models
from django.db.models import Q
from django.core.exceptions import ValidationError

from core.models import BaseModel
from patients.models import Patient

from .constants import (
    GRAVITE_ALLERGIE_CHOICES,
    STATUT_ALLERGIE_CHOICES,
    CLASSIFICATION_ALLERGIE_CHOICES,
)


def _utilisateur_fk():
    """FK 'cree_par' commune aux modèles traçables (nullable)."""
    return models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='+',
        verbose_name='Créé par',
        help_text="Utilisateur ayant saisi l'antécédent (traçabilité).",
    )


# ---------------------------------------------------------------------------
# Antécédent médical
# ---------------------------------------------------------------------------
class AntecedentMedical(BaseModel):
    patient = models.ForeignKey(
        Patient, on_delete=models.CASCADE,
        related_name='antecedents_medicaux',
        verbose_name='Patient',
    )
    contexte = models.TextField(
        blank=True,
        verbose_name='Pathologie / contexte médical',
        help_text="Description libre de la pathologie ou du contexte médical "
                  "(ex. paludisme à répétition, asthme depuis l'enfance…).",
    )
    date_periode = models.DateField(
        null=True, blank=True,
        verbose_name='Date / période',
        help_text="Date approximative de survenue ou de diagnostic.",
    )
    date_approximatif = models.BooleanField(
        default=False,
        verbose_name='Date approximative',
        help_text="Cocher si la date saisie est une estimation.",
    )
    duree = models.CharField(
        max_length=100, blank=True,
        verbose_name='Durée',
        help_text="Durée ou chronicité (ex. « 3 jours », « depuis 2018 », « 2 semaines »).",
    )
    traitement_recu = models.TextField(
        blank=True, verbose_name='Traitement reçu',
    )
    cree_par = _utilisateur_fk()

    class Meta(BaseModel.Meta):
        verbose_name = 'Antécédent médical'
        verbose_name_plural = 'Antécédents médicaux'
        ordering = ['-date_periode', '-created_at']

    def __str__(self):
        if self.contexte:
            apercu = self.contexte if len(self.contexte) <= 40 else self.contexte[:40] + '…'
            return f"{apercu} — {self.patient.numero_patient}"
        return f"Antécédent médical — {self.patient.numero_patient}"


# ---------------------------------------------------------------------------
# Antécédent chirurgical
# ---------------------------------------------------------------------------
class AntecedentChirurgical(BaseModel):
    patient = models.ForeignKey(
        Patient, on_delete=models.CASCADE,
        related_name='antecedents_chirurgicaux',
        verbose_name='Patient',
    )
    contexte = models.TextField(
        blank=True,
        verbose_name='Détails de la chirurgie',
        help_text="Description libre de l'intervention (ex. appendicectomie par "
                  "cœlioscopie, césarienne en urgence…).",
    )
    indication = models.TextField(
        blank=True,
        verbose_name='Indication',
        help_text="Motif / pathologie ayant conduit à l'intervention.",
    )
    date_periode = models.DateField(
        null=True, blank=True,
        verbose_name="Date / période de l'intervention",
    )
    date_approximatif = models.BooleanField(
        default=False,
        verbose_name='Date approximative',
        help_text="Cocher si la date saisie est une estimation.",
    )
    duree = models.CharField(
        max_length=100, blank=True,
        verbose_name='Durée',
        help_text="Durée de l'intervention ou de la convalescence (ex. « 2 h », « 6 semaines »).",
    )
    complications = models.TextField(
        blank=True, verbose_name='Complications',
    )
    cree_par = _utilisateur_fk()

    class Meta(BaseModel.Meta):
        verbose_name = 'Antécédent chirurgical'
        verbose_name_plural = 'Antécédents chirurgicaux'
        ordering = ['-date_periode', '-created_at']

    def __str__(self):
        base = self.contexte or self.indication or 'sans indication'
        apercu = base if len(base) <= 50 else base[:50] + '…'
        return f"Chir. — {apercu} ({self.patient.numero_patient})"


# ---------------------------------------------------------------------------
# Antécédent familial
# ---------------------------------------------------------------------------
class AntecedentFamilial(BaseModel):
    patient = models.ForeignKey(
        Patient, on_delete=models.CASCADE,
        related_name='antecedents_familiaux',
        verbose_name='Patient',
    )
    rang_fratrie = models.CharField(
        max_length=20, blank=True,
        verbose_name='Rang dans la fratrie',
        help_text="Ex. « 1er », « 2e », « jumelle », « aîné ».",
    )
    etat_sante_ascendant_maternel = models.TextField(
        blank=True, verbose_name='État de santé — ascendants maternels',
        help_text="Pathologies connues du côté maternel.",
    )
    etat_sante_ascendant_paternel = models.TextField(
        blank=True, verbose_name='État de santé — ascendants paternels',
        help_text="Pathologies connues du côté paternel.",
    )
    etat_sante_collateraux = models.TextField(
        blank=True, verbose_name='État de santé des collatéraux',
    )
    tares_familiales = models.JSONField(
        default=list, blank=True,
        verbose_name='Tares familiales',
        help_text="Liste de codes issus de TARES_FAMILIALES_CHOICES.",
    )
    cree_par = _utilisateur_fk()

    class Meta(BaseModel.Meta):
        verbose_name = 'Antécédent familial'
        verbose_name_plural = 'Antécédents familiaux'
        ordering = ['-created_at']

    def __str__(self):
        return f"Fam. — {self.patient.numero_patient}"

    def clean(self):
        super().clean()
        if self.tares_familiales in (None, ''):
            self.tares_familiales = []
        if not isinstance(self.tares_familiales, list):
            raise ValidationError({
                'tares_familiales': "Doit être une liste de codes."
            })


# ---------------------------------------------------------------------------
# Maladie chronique
# ---------------------------------------------------------------------------
class MaladieChronique(BaseModel):
    patient = models.ForeignKey(
        Patient, on_delete=models.CASCADE,
        related_name='maladies_chroniques',
        verbose_name='Patient',
    )
    pathologie = models.CharField(max_length=255, verbose_name='Pathologie')
    traitement = models.TextField(blank=True, verbose_name='Traitement')
    medecin_traitant = models.CharField(
        max_length=255, blank=True, verbose_name='Médecin traitant',
    )
    connu_depuis = models.DateField(
        null=True, blank=True, verbose_name='Connu depuis',
    )
    observations = models.TextField(blank=True, verbose_name='Observations')
    cree_par = _utilisateur_fk() 
    
    class Meta(BaseModel.Meta):
        verbose_name = 'Maladie chronique'
        verbose_name_plural = 'Maladies chroniques'
        ordering = ['pathologie', '-created_at']

    def __str__(self):
        return f"{self.pathologie} ({self.patient.numero_patient})"


# ---------------------------------------------------------------------------
# Allergie
# ---------------------------------------------------------------------------
class Allergie(BaseModel):
    patient = models.ForeignKey(
        Patient, on_delete=models.CASCADE,
        related_name='allergies',
        verbose_name='Patient',
    )
    allergene = models.CharField(max_length=255, verbose_name='Allergène')
    classification = models.CharField(
        max_length=20, choices=CLASSIFICATION_ALLERGIE_CHOICES,
        default='medicamenteuse', verbose_name='Classification',
    )
    type_reaction = models.CharField(
        max_length=255, blank=True, verbose_name='Type de réaction',
    )
    manifestations = models.TextField(blank=True, verbose_name='Manifestations')
    gravite = models.CharField(
        max_length=20, choices=GRAVITE_ALLERGIE_CHOICES,
        default='legere', verbose_name='Gravité',
    )
    date_decouverte = models.DateField(
        null=True, blank=True, verbose_name='Date de découverte',
    )
    statut = models.CharField(
        max_length=20, choices=STATUT_ALLERGIE_CHOICES,
        default='actif', verbose_name='Statut',
    )
    observations = models.TextField(blank=True, verbose_name='Observations')
    cree_par = _utilisateur_fk()

    class Meta(BaseModel.Meta):
        verbose_name = 'Allergie'
        verbose_name_plural = 'Allergies'
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['patient', 'allergene'],
                condition=Q(statut='actif'),
                name='uniq_allergie_active_patient_allergene',
            ),
        ]

    def __str__(self):
        return f"{self.allergene} ({self.get_gravite_display()}) — {self.patient.numero_patient}"
    

