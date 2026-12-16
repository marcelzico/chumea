from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models
from django.utils import timezone

from core.models import BaseModel
from .constants import PROFIL_CHOICES, SPECIALITE_CHOICES
from .managers import UtilisateurManager


class Profil(BaseModel):
    code = models.CharField(max_length=32, unique=True, verbose_name='Code')
    libelle = models.CharField(max_length=128, verbose_name='Libellé')
    description = models.TextField(blank=True, verbose_name='Description')

    class Meta(BaseModel.Meta):
        verbose_name = 'Profil'
        verbose_name_plural = 'Profils'

    def __str__(self):
        return self.libelle


class Utilisateur(AbstractBaseUser, PermissionsMixin, BaseModel):
    """Utilisateur custom du socle CHUMEA. Email = identifiant."""

    email = models.EmailField(unique=True, verbose_name='Email')
    nom = models.CharField(max_length=128, verbose_name='Nom')
    prenom = models.CharField(max_length=128, verbose_name='Prénom')
    telephone = models.CharField(max_length=32, blank=True, verbose_name='Téléphone')
    profil = models.ForeignKey(
        Profil, null=True, blank=True,
        on_delete=models.SET_NULL, related_name='utilisateurs',
        verbose_name='Profil',
    )
    profil_code = models.CharField(
        max_length=32, choices=PROFIL_CHOICES, blank=True,
        verbose_name='Type de profil',
    )
    specialite = models.CharField(
        max_length=32, choices=SPECIALITE_CHOICES, blank=True,
        verbose_name='Spécialité',
    )
    is_active = models.BooleanField(default=True, verbose_name='Actif')
    is_staff = models.BooleanField(default=False, verbose_name='Accès admin')
    date_joined = models.DateTimeField(default=timezone.now, verbose_name="Date d'inscription")

    objects = UtilisateurManager()
    all_objects = models.Manager()  # inclut les soft-deleted

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['nom', 'prenom']

    class Meta(BaseModel.Meta):
        verbose_name = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'

    def __str__(self):
        return f"{self.prenom} {self.nom} <{self.email}>"

    @property
    def nom_complet(self):
        return f"{self.prenom} {self.nom}".strip()

    def get_full_name(self):
        return self.nom_complet

    def get_short_name(self):
        return self.prenom


class Doctor(Utilisateur):
    """Médecin — proxy spécialisé."""
    class Meta:
        proxy = True
        verbose_name = 'Médecin'
        verbose_name_plural = 'Médecins'


class Nurse(Utilisateur):
    """Infirmier(ère) — proxy spécialisé."""
    class Meta:
        proxy = True
        verbose_name = 'Infirmier(ère)'
        verbose_name_plural = 'Infirmiers(ères)'


class Administrator(Utilisateur):
    """Administrateur — proxy spécialisé."""
    class Meta:
        proxy = True
        verbose_name = 'Administrateur'
        verbose_name_plural = 'Administrateurs'


class Intern(Utilisateur):
    """Interne — proxy spécialisé."""
    class Meta:
        proxy = True
        verbose_name = 'Interne'
        verbose_name_plural = 'Internes'


class Student(Utilisateur):
    """Étudiant — proxy spécialisé."""
    class Meta:
        proxy = True
        verbose_name = 'Étudiant'
        verbose_name_plural = 'Étudiants'


class ResponsableService(Utilisateur):
    """Responsable de service — proxy spécialisé."""
    class Meta:
        proxy = True
        verbose_name = 'Responsable de service'
        verbose_name_plural = 'Responsables de service'
    
