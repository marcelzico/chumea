"""
Abstracts du module M08 observations.

Convention socle :
- Tous les modèles héritent de BaseModel (UUID, timestamps, soft delete).
- cree_par = FK vers settings.AUTH_USER_MODEL (JAMAIS un CharField).
"""
from django.conf import settings
from django.db import models
from django.utils import timezone

from core.models import BaseModel
from .constants import (
    APPAREIL_CHOICES,
    PRESENT_CHOICES,
    STATUT_CHOICES,
    TEMPS_CHOICES,
    TYPE_VALEUR_CHOICES,
)


# ============================================================
# TEMPLATES — abstracts
# ============================================================

class AbstractTemplate(BaseModel):
    """Template racine (observation initiale OU évolution)."""

    nom = models.CharField(max_length=200, verbose_name="Nom")
    description = models.TextField(blank=True, verbose_name="Description")
    version = models.PositiveIntegerField(default=1, verbose_name="Version")
    est_actif = models.BooleanField(default=True, verbose_name="Actif")
    est_par_defaut = models.BooleanField(default=False, verbose_name="Par défaut")

    class Meta:
        abstract = True
        ordering = ["nom", "-version"]
        verbose_name = "Template"
        verbose_name_plural = "Templates"

    def __str__(self):
        return f"{self.nom} v{self.version}"


class AbstractAppareilTemplate(BaseModel):
    """Appareil d'un template (ex. digestif, respiratoire…)."""

    appareil = models.CharField(
        max_length=50, choices=APPAREIL_CHOICES, verbose_name="Appareil",
    )
    ordre = models.PositiveIntegerField(default=0, verbose_name="Ordre")
    description = models.TextField(blank=True, verbose_name="Description")

    class Meta:
        abstract = True
        ordering = ["ordre"]
        verbose_name = "Appareil (template)"
        verbose_name_plural = "Appareils (template)"

    def __str__(self):
        return f"{self.get_appareil_display()} (#{self.ordre})"


class AbstractTempsTemplate(BaseModel):
    """Temps d'un appareil (inspection, palpation…)."""

    nom = models.CharField(
        max_length=50, choices=TEMPS_CHOICES, verbose_name="Temps",
    )
    ordre = models.PositiveIntegerField(default=0, verbose_name="Ordre")
    description = models.TextField(blank=True, verbose_name="Description")

    class Meta:
        abstract = True
        ordering = ["ordre"]
        verbose_name = "Temps (template)"
        verbose_name_plural = "Temps (template)"

    def __str__(self):
        return f"{self.get_nom_display()} (#{self.ordre})"


class AbstractSigneCocherTemplate(BaseModel):
    """Signe à cocher (présent / absent / non évalué)."""

    nom = models.CharField(max_length=200, verbose_name="Nom")
    ordre = models.PositiveIntegerField(default=0, verbose_name="Ordre")
    description = models.TextField(blank=True, verbose_name="Description")

    class Meta:
        abstract = True
        ordering = ["ordre"]
        verbose_name = "Signe à cocher (template)"
        verbose_name_plural = "Signes à cocher (template)"

    def __str__(self):
        return self.nom


class AbstractSigneCompleterTemplate(BaseModel):
    """Signe à compléter (valeur texte / nombre / choix / échelle)."""

    nom = models.CharField(max_length=200, verbose_name="Nom")
    type_valeur = models.CharField(
        max_length=20, choices=TYPE_VALEUR_CHOICES, default="texte",
        verbose_name="Type de valeur",
    )
    options = models.JSONField(default=list, blank=True, verbose_name="Options")
    unite = models.CharField(max_length=30, blank=True, verbose_name="Unité")
    valeur_min = models.FloatField(null=True, blank=True, verbose_name="Valeur min")
    valeur_max = models.FloatField(null=True, blank=True, verbose_name="Valeur max")
    ordre = models.PositiveIntegerField(default=0, verbose_name="Ordre")
    description = models.TextField(blank=True, verbose_name="Description")

    class Meta:
        abstract = True
        ordering = ["ordre"]
        verbose_name = "Signe à compléter (template)"
        verbose_name_plural = "Signes à compléter (template)"

    def __str__(self):
        return f"{self.nom} ({self.get_type_valeur_display()})"


# ============================================================
# INSTANCES — abstracts
# ============================================================

class AbstractInstance(BaseModel):
    """Instance racine (observation initiale OU évolution d'un patient)."""

    patient = models.ForeignKey(
        "patients.Patient",
        on_delete=models.CASCADE,
        related_name="%(class)s_set",
        verbose_name="Patient",
    )
    date_heure = models.DateTimeField(
        default=timezone.now, verbose_name="Date et heure",
    )
    statut = models.CharField(
        max_length=20, choices=STATUT_CHOICES, default="en_cours",
        verbose_name="Statut",
    )
    conclusion = models.TextField(blank=True, verbose_name="Conclusion")
    # Convention socle 18 : cree_par = FK vers AUTH_USER_MODEL, JAMAIS CharField.
    cree_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="+",
        verbose_name="Créé par",
    )

    class Meta:
        abstract = True
        ordering = ["-date_heure"]
        verbose_name = "Instance"
        verbose_name_plural = "Instances"
        indexes = [
            models.Index(fields=["patient", "-date_heure"]),
            models.Index(fields=["statut"]),
        ]

    def __str__(self):
        return f"{self._meta.verbose_name} — {self.patient} ({self.date_heure:%Y-%m-%d %H:%M})"


class AbstractAppareilInstance(BaseModel):
    """Appareil d'une instance."""

    ordre = models.PositiveIntegerField(default=0, verbose_name="Ordre")
    observations = models.TextField(blank=True, verbose_name="Observations")

    class Meta:
        abstract = True
        ordering = ["ordre"]
        verbose_name = "Appareil (instance)"
        verbose_name_plural = "Appareils (instance)"

    def __str__(self):
        return f"Appareil #{self.ordre}"


class AbstractTempsInstance(BaseModel):
    """Temps d'un appareil d'instance."""

    ordre = models.PositiveIntegerField(default=0, verbose_name="Ordre")
    observations = models.TextField(blank=True, verbose_name="Observations")

    class Meta:
        abstract = True
        ordering = ["ordre"]
        verbose_name = "Temps (instance)"
        verbose_name_plural = "Temps (instance)"

    def __str__(self):
        return f"Temps #{self.ordre}"


class AbstractSigneCocherInstance(BaseModel):
    """Valeur d'un signe à cocher pour une instance."""

    present = models.CharField(
        max_length=20, choices=PRESENT_CHOICES, default="non_evalue",
        verbose_name="Présence",
    )
    date_heure = models.DateTimeField(
        auto_now_add=True, verbose_name="Date et heure",
    )
    # Convention socle 18 : FK, pas CharField.
    cree_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="+",
        verbose_name="Créé par",
    )

    class Meta:
        abstract = True
        verbose_name = "Signe à cocher (instance)"
        verbose_name_plural = "Signes à cocher (instance)"

    def __str__(self):
        return f"{self.get_present_display()}"


class AbstractSigneCompleterInstance(BaseModel):
    """Valeur d'un signe à compléter pour une instance."""

    valeur_texte = models.TextField(blank=True, verbose_name="Valeur (texte)")
    valeur_nombre = models.FloatField(
        null=True, blank=True, verbose_name="Valeur (nombre)",
    )
    valeur_choix = models.CharField(
        max_length=100, blank=True, verbose_name="Valeur (choix)",
    )
    valeur_choix_multiple = models.JSONField(
        default=list, blank=True, verbose_name="Valeur (choix multiple)",
    )
    unite = models.CharField(max_length=30, blank=True, verbose_name="Unité")
    date_heure = models.DateTimeField(
        auto_now_add=True, verbose_name="Date et heure",
    )
    # Convention socle 18 : FK, pas CharField.
    cree_par = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="+",
        verbose_name="Créé par",
    )

    class Meta:
        abstract = True
        verbose_name = "Signe à compléter (instance)"
        verbose_name_plural = "Signes à compléter (instance)"

    def __str__(self):
        return self.valeur_affichee

    @property
    def valeur_affichee(self) -> str:
        if self.valeur_texte:
            return self.valeur_texte
        if self.valeur_nombre is not None:
            return f"{self.valeur_nombre} {self.unite}".strip()
        if self.valeur_choix:
            return self.valeur_choix
        if self.valeur_choix_multiple:
            return ", ".join(str(v) for v in self.valeur_choix_multiple)
        return "—"

