from django.db import models

# Create your models here.
"""
Modèles M11 — app actes.

Dépendances externes (nullables + lazy string) :
- patients.Patient (M04, socle)
- parcours.EpisodeATU / parcours.Hospitalisation (M10, nullable)
"""
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from core.models import BaseModel
from core.utils import xor_constraint

from . import constants


# ╔════════════════════════════════════════════════════════════╗
# ║  PRESCRIPTION                                              ║
# ╚════════════════════════════════════════════════════════════╝

class Prescription(BaseModel):
    patient = models.ForeignKey(
        'patients.Patient', on_delete=models.CASCADE,
        related_name='prescriptions', verbose_name='Patient',
    )
    episode_atu = models.ForeignKey(
        'parcours.EpisodeATU', on_delete=models.CASCADE,
        null=True, blank=True, related_name='prescriptions',
        verbose_name='Épisode ATU',
    )
    hospitalisation = models.ForeignKey(
        'parcours.Hospitalisation', on_delete=models.CASCADE,
        null=True, blank=True, related_name='prescriptions',
        verbose_name='Hospitalisation',
    )
    version = models.PositiveIntegerField(default=1, verbose_name='Version')
    type_ajustement = models.CharField(
        max_length=32, choices=constants.TYPE_AJUSTEMENT_CHOICES,
        default='initial', verbose_name="Type d'ajustement",
    )
    motif_ajustement = models.TextField(blank=True, verbose_name="Motif d'ajustement")
    date_heure = models.DateTimeField(default=timezone.now, verbose_name='Date et heure')
    id_prescripteur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+', verbose_name='Prescripteur',
    )
    but = models.TextField(blank=True, verbose_name='But')
    symptomatique = models.BooleanField(default=False, verbose_name='Symptomatique')
    etiologique = models.BooleanField(default=False, verbose_name='Étiologique')
    surveillance = models.TextField(blank=True, verbose_name='Surveillance')
    notes_cliniques = models.TextField(blank=True, verbose_name='Notes cliniques')

    _clean_xor = staticmethod(xor_constraint('episode_atu', 'hospitalisation'))

    class Meta(BaseModel.Meta):
        verbose_name = 'Prescription'
        verbose_name_plural = 'Prescriptions'
        ordering = ['-date_heure']
        indexes = [
            models.Index(fields=['patient', '-date_heure']),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=['patient', 'version'],
                name='unique_prescription_version_par_patient',
            ),
        ]

    def __str__(self):
        return f"Prescription v{self.version} — {self.patient.numero_patient}"

    def clean(self):
        super().clean()
        type(self)._clean_xor(self)


# ╔════════════════════════════════════════════════════════════╗
# ║  PRESCRIPTION ITEM                                         ║
# ╚════════════════════════════════════════════════════════════╝

class PrescriptionItem(BaseModel):
    prescription = models.ForeignKey(
        Prescription, on_delete=models.CASCADE,
        related_name='items', verbose_name='Prescription',
    )
    type = models.CharField(
        max_length=32, choices=constants.TYPE_PRESCRIPTION_CHOICES,
        default='medicament', verbose_name='Type',
    )
    nom = models.CharField(max_length=255, verbose_name='Nom')
    forme_galenique = models.CharField(
        max_length=32, choices=constants.FORME_GALENIQUE_CHOICES,
        blank=True, verbose_name='Forme galénique',
    )
    dosage = models.CharField(max_length=128, blank=True, verbose_name='Dosage')
    administration_route = models.CharField(
        max_length=32, choices=constants.ADMINISTRATION_ROUTE_CHOICES,
        blank=True, verbose_name="Voie d'administration",
    )
    frequence = models.CharField(max_length=128, blank=True, verbose_name='Fréquence')
    duree = models.CharField(max_length=64, blank=True, verbose_name='Durée')
    quantite = models.CharField(max_length=64, blank=True, verbose_name='Quantité')
    date_debut = models.DateTimeField(
        null=True, blank=True, verbose_name='Date de début',
    )
    date_fin = models.DateTimeField(
        null=True, blank=True, verbose_name='Date de fin',
    )
    instructions = models.TextField(blank=True, verbose_name='Instructions')
    administre = models.BooleanField(default=False, verbose_name='Administré')

    class Meta(BaseModel.Meta):
        verbose_name = 'Item de prescription'
        verbose_name_plural = 'Items de prescription'
        ordering = ['prescription', 'nom']

    def __str__(self):
        return f"{self.nom} — {self.prescription_id}"


# ╔════════════════════════════════════════════════════════════╗
# ║  ADMINISTRATION                                            ║
# ╚════════════════════════════════════════════════════════════╝

class Administration(BaseModel):
    prescription_item = models.ForeignKey(
        PrescriptionItem, on_delete=models.CASCADE,
        related_name='administrations', verbose_name='Item de prescription',
    )
    date_administration = models.DateTimeField(
        default=timezone.now, verbose_name="Date d'administration",
    )
    id_professionnel = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+',
        verbose_name='Professionnel',
    )
    notes = models.TextField(blank=True, verbose_name='Notes')

    class Meta(BaseModel.Meta):
        verbose_name = 'Administration'
        verbose_name_plural = 'Administrations'
        ordering = ['-date_administration']

    def __str__(self):
        return f"Administration — {self.prescription_item.nom} ({self.date_administration:%Y-%m-%d %H:%M})"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Mettre à jour le flag administré sur l'item
        if not self.prescription_item.administre:
            self.prescription_item.administre = True
            self.prescription_item.save(update_fields=['administre', 'updated_at'])


# ╔════════════════════════════════════════════════════════════╗
# ║  EXAMEN PRESCRIPTION                                       ║
# ╚════════════════════════════════════════════════════════════╝

class ExamenPrescription(BaseModel):
    patient = models.ForeignKey(
        'patients.Patient', on_delete=models.CASCADE,
        related_name='examens', verbose_name='Patient',
    )
    episode_atu = models.ForeignKey(
        'parcours.EpisodeATU', on_delete=models.CASCADE,
        null=True, blank=True, related_name='examens',
        verbose_name='Épisode ATU',
    )
    hospitalisation = models.ForeignKey(
        'parcours.Hospitalisation', on_delete=models.CASCADE,
        null=True, blank=True, related_name='examens',
        verbose_name='Hospitalisation',
    )
    type_examen = models.CharField(
        max_length=32, choices=constants.TYPE_EXAMEN_CHOICES,
        verbose_name="Type d'examen",
    )
    nom_examen = models.CharField(max_length=255, verbose_name="Nom de l'examen")
    nom_examen_autre = models.CharField(max_length=255, blank=True, verbose_name='Autre examen')
    motif = models.TextField(blank=True, verbose_name='Motif')
    date_heure_prescription = models.DateTimeField(
        default=timezone.now, verbose_name='Date et heure de prescription',
    )
    id_prescripteur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+', verbose_name='Prescripteur',
    )
    service_destinataire = models.CharField(max_length=255, blank=True, verbose_name='Service destinataire')
    statut = models.CharField(
        max_length=32, choices=constants.STATUT_EXAMEN_CHOICES,
        default='prescrit', verbose_name='Statut',
    )
    resultat = models.TextField(blank=True, verbose_name='Résultat')
    unite = models.CharField(max_length=64, blank=True, verbose_name='Unité')
    valeurs_reference = models.CharField(max_length=255, blank=True, verbose_name='Valeurs de référence')
    date_realisation = models.DateTimeField(
        null=True, blank=True, verbose_name='Date de réalisation',
    )
    date_validation = models.DateTimeField(
        null=True, blank=True, verbose_name='Date de validation',
    )
    id_professionnel_validateur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+',
        verbose_name='Professionnel validateur',
    )
    interpretation = models.TextField(blank=True, verbose_name='Interprétation')
    conclusion = models.TextField(blank=True, verbose_name='Conclusion')
    document_associe = models.FileField(
        upload_to='actes/examens/%Y/%m/', blank=True, null=True,
        verbose_name='Document associé',
    )

    _clean_xor = staticmethod(xor_constraint('episode_atu', 'hospitalisation'))

    class Meta(BaseModel.Meta):
        verbose_name = 'Examen prescrit'
        verbose_name_plural = 'Examens prescrits'
        ordering = ['-date_heure_prescription']
        indexes = [
            models.Index(fields=['patient', '-date_heure_prescription']),
            models.Index(fields=['statut']),
            models.Index(fields=['type_examen']),
        ]

    def __str__(self):
        return f"{self.nom_examen} ({self.get_type_examen_display()}) — {self.patient.numero_patient}"

    def clean(self):
        super().clean()
        type(self)._clean_xor(self)

    def valider(self, utilisateur=None):
        if self.statut == 'valide':
            return
        self.statut = 'valide'
        self.date_validation = timezone.now()
        if utilisateur is not None:
            self.id_professionnel_validateur = utilisateur
        self.save(update_fields=[
            'statut', 'date_validation',
            'id_professionnel_validateur', 'updated_at',
        ])

