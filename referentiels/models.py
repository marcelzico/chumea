from django.db import models

from core.models import BaseModel
from . import constants


class Hopital(BaseModel):
    nom = models.CharField(max_length=255, verbose_name='Nom')
    code = models.CharField(max_length=32, unique=True, verbose_name='Code')
    adresse = models.CharField(max_length=255, blank=True, verbose_name='Adresse')
    telephone = models.CharField(max_length=32, blank=True, verbose_name='Téléphone')
    email = models.EmailField(blank=True, verbose_name='Email')

    class Meta(BaseModel.Meta):
        verbose_name = 'Hôpital'
        verbose_name_plural = 'Hôpitaux'

    def __str__(self):
        return f"{self.code} — {self.nom}"

    @property
    def nom_complet(self):
        return f"{self.hopital.code} → {self.nom}"
    

class Service(BaseModel):
    hopital = models.ForeignKey(
        Hopital, on_delete=models.CASCADE, related_name='services',
        verbose_name='Hôpital',
    )
    nom = models.CharField(max_length=255, verbose_name='Nom')
    code = models.CharField(max_length=32, verbose_name='Code')
    description = models.TextField(blank=True, verbose_name='Description')

    class Meta(BaseModel.Meta):
        verbose_name = 'Service'
        verbose_name_plural = 'Services'
        constraints = [
            models.UniqueConstraint(
                fields=['hopital', 'code'], name='unique_service_code_par_hopital'
            ),
            models.UniqueConstraint(fields=['code'], name='unique_service_code'),
        ]


    def __str__(self):
        return f"{self.nom} ({self.hopital.code})"


class Chambre(BaseModel):
    service = models.ForeignKey(
        Service, on_delete=models.CASCADE, related_name='chambres',
        verbose_name='Service',
    )
    numero = models.CharField(max_length=32, verbose_name='Numéro')
    etage = models.CharField(max_length=16, blank=True, verbose_name='Étage')
    capacite = models.PositiveSmallIntegerField(default=1, verbose_name='Capacité')

    class Meta(BaseModel.Meta):
        verbose_name = 'Chambre'
        verbose_name_plural = 'Chambres'
        constraints = [
            models.UniqueConstraint(
                fields=['service', 'numero'], name='unique_chambre_numero_par_service'
            )
        ]

    def __str__(self):
        return f"Chambre {self.numero} — {self.service.nom}"

    @property
    def nom_complet(self):
        return f"{self.service.nom} → Chambre {self.numero}"
    

class Materiel(BaseModel):
    nom = models.CharField(max_length=255, verbose_name='Nom')
    code = models.CharField(max_length=32, unique=True, verbose_name='Code')
    description = models.TextField(blank=True, verbose_name='Description')
    quantite = models.PositiveIntegerField(default=0, verbose_name='Quantité')

    class Meta(BaseModel.Meta):
        verbose_name = 'Matériel'
        verbose_name_plural = 'Matériels'

    def __str__(self):
        return f"{self.code} — {self.nom}"


class NiveauPriorite(BaseModel):
    code = models.CharField(max_length=32, unique=True, verbose_name='Code')
    libelle = models.CharField(max_length=64, verbose_name='Libellé')
    niveau = models.CharField(
        max_length=16,
        choices=constants.NIVEAU_PRIORITE_CHOICES,
        default='normal',
        verbose_name='Niveau',
    )
    couleur = models.CharField(max_length=16, blank=True, verbose_name='Couleur (hex)')

    class Meta(BaseModel.Meta):
        verbose_name = 'Niveau de priorité'
        verbose_name_plural = 'Niveaux de priorité'
        ordering = ['niveau']

    def __str__(self):
        return f"{self.libelle} ({self.get_niveau_display()})"


class StatutLit(BaseModel):
    code = models.CharField(max_length=32, unique=True, verbose_name='Code')
    libelle = models.CharField(max_length=64, verbose_name='Libellé')
    statut = models.CharField(
        max_length=16,
        choices=constants.STATUT_LIT_CHOICES,
        default='libre',
        verbose_name='Statut',
    )

    class Meta(BaseModel.Meta):
        verbose_name = 'Statut de lit'
        verbose_name_plural = 'Statuts de lit'

    def __str__(self):
        return self.libelle


class Module(BaseModel):
    code = models.CharField(max_length=32, unique=True, verbose_name='Code')
    nom = models.CharField(max_length=255, verbose_name='Nom')
    description = models.TextField(blank=True, verbose_name='Description')
    actif = models.BooleanField(default=True, verbose_name='Actif')

    class Meta(BaseModel.Meta):
        verbose_name = 'Module'
        verbose_name_plural = 'Modules'

    def __str__(self):
        return f"{self.code} — {self.nom}"


class Action(BaseModel):
    code = models.CharField(max_length=32, unique=True, verbose_name='Code')
    nom = models.CharField(max_length=255, verbose_name='Nom')
    description = models.TextField(blank=True, verbose_name='Description')

    class Meta(BaseModel.Meta):
        verbose_name = 'Action'
        verbose_name_plural = 'Actions'

    def __str__(self):
        return self.code

