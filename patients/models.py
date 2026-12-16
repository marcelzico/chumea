from datetime import date

from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q

from core.models import BaseModel
from geographie.models import Commune, Fokontany
from .constants import (
    GENRE_CHOICES, CONTACT_CHOIX, QUALITE_CHOICES,
    GROUPE_SANGUIN_CHOICES, CONTEXTE_DOCUMENT_CHOICES,
    STATUT_DOCUMENT_CHOICES,
)


class PatientQuerySet(models.QuerySet):
    """QuerySet avec recherche anti-doublon pour Patient."""

    def rechercher(self, nom=None, prenom=None, date_naissance=None,
            genre=None, telephone=None):
        qs = self.filter(is_deleted=False)
        if nom:
            qs = qs.filter(nom__icontains=nom.strip())
        if prenom:
            qs = qs.filter(prenom__icontains=prenom.strip())
        if date_naissance:
            qs = qs.filter(date_naissance=date_naissance)
        if genre:
            qs = qs.filter(genre=genre)
        if telephone:
            qs = qs.filter(telephone=telephone)
        return qs.order_by('nom', 'prenom', 'date_naissance')


class Patient(BaseModel):
    numero_patient = models.CharField(
        max_length=32, unique=True, db_index=True,
        verbose_name='Numéro patient',
    )
    nom = models.CharField(max_length=128, verbose_name='Nom')
    prenom = models.CharField(max_length=128, verbose_name='Prénom')
    genre = models.CharField(max_length=1, choices=GENRE_CHOICES, verbose_name='Genre')
    date_naissance = models.DateField(verbose_name='Date de naissance')
    lieu_naissance = models.CharField(max_length=255, blank=True, verbose_name='Lieu de naissance')
    adresse_exacte = models.TextField(blank=True, verbose_name='Adresse exacte')
    commune = models.ForeignKey(
        Commune, null=True, blank=True, on_delete=models.SET_NULL,
        related_name='patients', verbose_name='Commune',
    )
    fokontany = models.ForeignKey(
        Fokontany, null=True, blank=True, on_delete=models.SET_NULL,
        related_name='patients', verbose_name='Fokontany (référentiel)',
    )
    # ---- NOUVEAU : fokontany en saisie libre ----
    fokontany_libre = models.CharField(
        max_length=255, blank=True,
        verbose_name='Fokontany (saisie libre)',
        help_text="Utiliser si le fokontany n'est pas dans le référentiel.",
    )
    telephone = models.CharField(max_length=32, blank=True, verbose_name='Téléphone')
    groupe_sanguin = models.CharField(
        max_length=8, choices=GROUPE_SANGUIN_CHOICES,
        default='inconnu', verbose_name='Groupe sanguin',
    )

    objects = PatientQuerySet.as_manager()
    all_objects = models.Manager()

    class Meta(BaseModel.Meta):
        verbose_name = 'Patient'
        verbose_name_plural = 'Patients'
        constraints = [
            models.UniqueConstraint(
                fields=['nom', 'prenom', 'date_naissance', 'genre'],
                name='unique_patient_identite',
            )
        ]
        indexes = [
            models.Index(fields=['nom', 'prenom']),
            models.Index(fields=['numero_patient']),
        ]

    def __str__(self):
        return f"{self.numero_patient} — {self.nom_complet}"

    @property
    def nom_complet(self):
        return f"{self.nom.upper()} {self.prenom}".strip()

    @property
    def age(self):
        today = date.today()
        return (
            today.year - self.date_naissance.year
            - ((today.month, today.day) < (self.date_naissance.month, self.date_naissance.day))
        )

    @property
    def age_mois(self):
        today = date.today()
        return (today.year - self.date_naissance.year) * 12 + (today.month - self.date_naissance.month) \
            - (1 if today.day < self.date_naissance.day else 0)

    @property
    def fokontany_affiche(self):
        """Affiche le fokontany référentiel si présent, sinon la saisie libre."""
        if self.fokontany:
            return self.fokontany.nom
        return self.fokontany_libre or '—'

    def clean(self):
        super().clean()
        # Validation souple : avertir mais ne pas bloquer sauf si non forcé
        if self.commune and self.fokontany and self.fokontany.commune_id != self.commune_id:
            if not getattr(self, '_forcer_incoherence', False):
                raise ValidationError(
                    "Le fokontany sélectionné n'appartient pas à la commune choisie. "
                    "Corrigez la sélection ou cochez « Forcer l'incohérence »."
                )

    def save(self, *args, **kwargs):
        if not self.numero_patient:
            from django.utils import timezone
            year = timezone.now().year
            last = (
                Patient.all_objects
                .filter(numero_patient__startswith=f'PAT-{year}-')
                .order_by('-numero_patient')
                .values_list('numero_patient', flat=True)
                .first()
            )
            if last:
                try:
                    seq = int(last.split('-')[-1]) + 1
                except ValueError:
                    seq = 1
            else:
                seq = 1
            self.numero_patient = f'PAT-{year}-{seq:06d}'
        super().save(*args, **kwargs)


class PersonneContacter(BaseModel):
    patient = models.ForeignKey(
        Patient, on_delete=models.CASCADE, related_name='contacts',
        verbose_name='Patient',
    )
    nom = models.CharField(max_length=128, verbose_name='Nom')
    prenom = models.CharField(max_length=128, blank=True, verbose_name='Prénom')
    relation = models.CharField(
        max_length=32, choices=CONTACT_CHOIX, verbose_name='Relation',
    )
    qualite = models.CharField(
        max_length=32, choices=QUALITE_CHOICES, blank=True,
        verbose_name='Qualité',
    )
    telephone = models.CharField(max_length=32, blank=True, verbose_name='Téléphone')
    adresse = models.TextField(blank=True, verbose_name='Adresse')
    principal = models.BooleanField(default=False, verbose_name='Contact principal')

    class Meta(BaseModel.Meta):
        verbose_name = 'Personne à contacter'
        verbose_name_plural = 'Personnes à contacter'

    def __str__(self):
        return f"{self.nom} ({self.get_relation_display()}) — {self.patient.numero_patient}"


class DocumentPatient(BaseModel):
    patient = models.ForeignKey(
        Patient, on_delete=models.CASCADE, related_name='documents',
        verbose_name='Patient',
    )
    titre = models.CharField(max_length=255, verbose_name='Titre')
    fichier = models.FileField(
        upload_to='patients/documents/%Y/%m/', blank=True, null=True,
        verbose_name='Fichier',
    )
    contexte = models.CharField(
        max_length=32, choices=CONTEXTE_DOCUMENT_CHOICES,
        default='admission', verbose_name='Contexte',
    )
    statut = models.CharField(
        max_length=16, choices=STATUT_DOCUMENT_CHOICES,
        default='brouillon', verbose_name='Statut',
    )
    description = models.TextField(blank=True, verbose_name='Description')

    class Meta(BaseModel.Meta):
        verbose_name = 'Document patient'
        verbose_name_plural = 'Documents patient'

    def __str__(self):
        return f"{self.titre} ({self.patient.numero_patient})"
    

