from django.db import models

from core.models import BaseModel
from patients.models import Patient
from .constants import (
    EDUCATION_CHOICES, STATUT_MARITAL_CHOICES, TYPE_MAISON_CHOICES,
    EAU_CHOICES, TYPE_TOILETTE_CHOICES, ECLAIRAGE_CHOICES,
    COMBUSTIBLE_CHOICES, NIVEAU_SOCIAL_CHOICES,
)


class Social(BaseModel):
    patient = models.OneToOneField(
        Patient, on_delete=models.CASCADE, related_name='fiche_sociale',
        verbose_name='Patient',
    )

    # Mère
    nom_mere = models.CharField(max_length=128, blank=True, verbose_name='Nom de la mère')
    age_mere = models.PositiveSmallIntegerField(null=True, blank=True, verbose_name='Âge de la mère')
    profession_mere = models.CharField(max_length=128, blank=True, verbose_name='Profession de la mère')
    education_mere = models.CharField(max_length=32, choices=EDUCATION_CHOICES, blank=True, verbose_name='Éducation de la mère')
    mere_vivant = models.BooleanField(null=True, blank=True, verbose_name='Mère vivante')

    # Père
    nom_pere = models.CharField(max_length=128, blank=True, verbose_name='Nom du père')
    age_pere = models.PositiveSmallIntegerField(null=True, blank=True, verbose_name='Âge du père')
    profession_pere = models.CharField(max_length=128, blank=True, verbose_name='Profession du père')
    education_pere = models.CharField(max_length=32, choices=EDUCATION_CHOICES, blank=True, verbose_name='Éducation du père')
    pere_vivant = models.BooleanField(null=True, blank=True, verbose_name='Père vivant')

    # Foyer
    statut_marital = models.CharField(max_length=32, choices=STATUT_MARITAL_CHOICES, blank=True, verbose_name='Statut marital')
    type_maison = models.CharField(max_length=32, choices=TYPE_MAISON_CHOICES, blank=True, verbose_name='Type de maison')
    nombre_chambres = models.PositiveSmallIntegerField(null=True, blank=True, verbose_name='Nombre de chambres')
    nombre_personnes = models.PositiveSmallIntegerField(null=True, blank=True, verbose_name='Nombre de personnes au foyer')
    cuisine_dehors = models.BooleanField(default=False, verbose_name='Cuisine dehors / séparée')

    # Hygiène
    eau = models.CharField(max_length=32, choices=EAU_CHOICES, blank=True, verbose_name="Source d'eau")
    eau_traitee = models.BooleanField(default=False, verbose_name='Eau traitée')
    toilette = models.CharField(max_length=32, choices=TYPE_TOILETTE_CHOICES, blank=True, verbose_name='Type de toilette')
    eclairage = models.CharField(max_length=32, choices=ECLAIRAGE_CHOICES, blank=True, verbose_name='Éclairage')
    combustible = models.CharField(max_length=32, choices=COMBUSTIBLE_CHOICES, blank=True, verbose_name='Combustible de cuisson')

    niveau_social = models.CharField(max_length=32, choices=NIVEAU_SOCIAL_CHOICES, blank=True, verbose_name='Niveau social')
    observations = models.TextField(blank=True, verbose_name='Observations')
    cree_par = models.ForeignKey(
        'utilisateur.Utilisateur', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        verbose_name='Créé par'
    )
    
    class Meta(BaseModel.Meta):
        verbose_name = 'Fiche sociale'
        verbose_name_plural = 'Fiches sociales'
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['patient'],
                condition=models.Q(is_deleted=False),
                name='unique_social_patient_actif',
            ),
        ]

    def __str__(self):
        return f"Fiche sociale — {self.patient.numero_patient} ({self.patient.nom_complet})"
    

