"""
Modèles de l'app developpement.

Structure :
- DeveloppementPsychomoteur (parent, FK Patient, historique)
    ├── DeveloppementLangage      (OneToOne)
    ├── DeveloppementMotricite    (OneToOne)
    ├── DeveloppementPrehension   (OneToOne)
    └── DeveloppementRelationnel  (OneToOne)
- DeveloppementStaturoPonderal  (FK Patient, historique + Z-scores LMS OMS)
- TannerGarcon (parent, FK Patient, historique)
    ├── TannerGarconPoilsPubiens  (OneToOne)
    └── TannerGarconGenital       (OneToOne)
- TannerFille (parent, FK Patient, historique)
    ├── TannerFillePoilsPubiens   (OneToOne)
    ├── TannerFilleSeins          (OneToOne)
    └── TannerFilleMenarche       (OneToOne)
"""
import csv
import math
from pathlib import Path

from django.db import models

from core.models import BaseModel
from patients.models import Patient
from .constants import CONCLUSION_DPM_CHOICES, MENARCHE_CHOICES


# ===========================================================================
# DPM — parent
# ===========================================================================
class DeveloppementPsychomoteur(BaseModel):
    patient = models.ForeignKey(
        Patient, on_delete=models.CASCADE, related_name='developpements',
        verbose_name='Patient',
    )
    date_evaluation = models.DateField(verbose_name="Date d'évaluation")
    conclusion = models.CharField(
        max_length=32, choices=CONCLUSION_DPM_CHOICES, blank=True,
        verbose_name='Conclusion',
    )
    observations = models.TextField(blank=True, verbose_name='Observations')
    cree_par = models.ForeignKey(
        'utilisateur.Utilisateur', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        verbose_name='Créé par'
    )
    
    class Meta(BaseModel.Meta):
        verbose_name = 'Développement psychomoteur'
        verbose_name_plural = 'Développements psychomoteurs'
        ordering = ['-date_evaluation', '-created_at']
        indexes = [models.Index(fields=['patient', '-date_evaluation'])]

    def __str__(self):
        return f"DPM — {self.patient.numero_patient} ({self.date_evaluation})"


# ===========================================================================
# DPM — 4 sous-domaines (OneToOne vers DPM parent, JSONField reponses)
# ===========================================================================
class _SousDomaineDPM(BaseModel):
    """Base abstraite pour les 4 sous-domaines DPM."""
    reponses = models.JSONField(
        default=dict, blank=True,
        verbose_name='Réponses',
        help_text="Dict {tranche_age: [codes des items cochés]}.",
    )

    class Meta(BaseModel.Meta):
        abstract = True
        ordering = ['-created_at']


class DeveloppementLangage(_SousDomaineDPM):
    dpm = models.OneToOneField(
        DeveloppementPsychomoteur, on_delete=models.CASCADE,
        related_name='langage', verbose_name='DPM',
    )

    class Meta(_SousDomaineDPM.Meta):
        verbose_name = 'Développement — Langage'
        verbose_name_plural = 'Développements — Langage'

    def __str__(self):
        return f"Langage — {self.dpm}"


class DeveloppementMotricite(_SousDomaineDPM):
    dpm = models.OneToOneField(
        DeveloppementPsychomoteur, on_delete=models.CASCADE,
        related_name='motricite', verbose_name='DPM',
    )

    class Meta(_SousDomaineDPM.Meta):
        verbose_name = 'Développement — Motricité'
        verbose_name_plural = 'Développements — Motricité'

    def __str__(self):
        return f"Motricité — {self.dpm}"


class DeveloppementPrehension(_SousDomaineDPM):
    dpm = models.OneToOneField(
        DeveloppementPsychomoteur, on_delete=models.CASCADE,
        related_name='prehension', verbose_name='DPM',
    )

    class Meta(_SousDomaineDPM.Meta):
        verbose_name = 'Développement — Préhension'
        verbose_name_plural = 'Développements — Préhension'

    def __str__(self):
        return f"Préhension — {self.dpm}"


class DeveloppementRelationnel(_SousDomaineDPM):
    dpm = models.OneToOneField(
        DeveloppementPsychomoteur, on_delete=models.CASCADE,
        related_name='relationnel', verbose_name='DPM',
    )

    class Meta(_SousDomaineDPM.Meta):
        verbose_name = 'Développement — Relationnel'
        verbose_name_plural = 'Développements — Relationnel'

    def __str__(self):
        return f"Relationnel — {self.dpm}"


# ===========================================================================
# Développement staturo-pondéral (croissance) + Z-scores LMS OMS
# ===========================================================================
class DeveloppementStaturoPonderal(BaseModel):
    patient = models.ForeignKey(
        Patient, on_delete=models.CASCADE, related_name='mesures_croissance',
        verbose_name='Patient',
    )
    date_mesure = models.DateField(verbose_name='Date de mesure')

    perimetre_cranien = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True,
        verbose_name='Périmètre crânien (cm)',
    )
    perimetre_thoracique = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True,
        verbose_name='Périmètre thoracique (cm)',
    )
    perimetre_brachial = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True,
        verbose_name='Périmètre brachial (cm)',
    )
    taille = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True,
        verbose_name='Taille (cm)',
    )
    poids = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True,
        verbose_name='Poids (kg)',
    )

    # Z-scores (calculés via calculer_z_scores(), null si CSV LMS absents)
    z_poids_age = models.FloatField(null=True, blank=True, verbose_name='Z poids/âge')
    z_taille_age = models.FloatField(null=True, blank=True, verbose_name='Z taille/âge')
    z_bmi_age = models.FloatField(null=True, blank=True, verbose_name='Z BMI/âge')
    z_poids_taille = models.FloatField(null=True, blank=True, verbose_name='Z poids/taille')
    imc = models.FloatField(null=True, blank=True, verbose_name='IMC')

    observations = models.TextField(blank=True, verbose_name='Observations')
    cree_par = models.ForeignKey(
        'utilisateur.Utilisateur', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        verbose_name='Créé par'
    )
    
    class Meta(BaseModel.Meta):
        verbose_name = 'Développement staturo-pondéral'
        verbose_name_plural = 'Développements staturo-pondéraux'
        ordering = ['-date_mesure', '-created_at']
        indexes = [models.Index(fields=['patient', '-date_mesure'])]

    def __str__(self):
        return f"Staturo-pondéral — {self.patient.numero_patient} ({self.date_mesure})"

    def _age_mois(self):
        """Âge en mois à la date de mesure."""
        d = self.date_mesure
        naiss = self.patient.date_naissance
        return (d.year - naiss.year) * 12 + (d.month - naiss.month) - (1 if d.day < naiss.day else 0)

    def _calculer_imc(self):
        if self.taille and self.poids and float(self.taille) > 0:
            t_m = float(self.taille) / 100
            return round(float(self.poids) / (t_m ** 2), 2)
        return None

    def calculer_z_scores(self):
        """
        Calcule les Z-scores via la méthode LMS OMS.
        Lit les CSV dans developpement/data/oms/ si présents.
        Ne lève pas d'erreur si les fichiers sont absents (Z-scores restent None).
        """
        self.imc = self._calculer_imc()
        age_mois = self._age_mois()
        sexe = 'boys' if self.patient.genre == 'M' else 'girls'

        base = Path(__file__).resolve().parent / 'data' / 'oms'

        def lire_lms(fichier, age_mois):
            path = base / fichier
            if not path.exists():
                return None
            try:
                with open(path, newline='', encoding='utf-8') as f:
                    for row in csv.DictReader(f):
                        # tolérance sur le nom de la colonne d'âge
                        for key in ('Age', 'Month', 'AgeMonths', 'age', 'month'):
                            if key in row and row[key] and int(float(row[key])) == age_mois:
                                return (float(row['L']), float(row['M']), float(row['S']))
            except (ValueError, KeyError):
                return None
            return None

        def z_score(valeur, lms):
            if valeur is None or lms is None:
                return None
            L, M, S = lms
            try:
                v = float(valeur)
                if L == 0:
                    return round(math.log(v / M) / S, 2)
                return round(((v / M) ** L - 1) / (L * S), 2)
            except (ValueError, ZeroDivisionError):
                return None

        # Poids / âge
        lms = lire_lms(f'wfa_{sexe}_0_5.csv', age_mois)
        self.z_poids_age = z_score(self.poids, lms)

        # Taille / âge
        lms = lire_lms(f'hfa_{sexe}_0_5.csv', age_mois)
        self.z_taille_age = z_score(self.taille, lms)

        # BMI / âge
        lms = lire_lms(f'bfa_{sexe}_0_5.csv', age_mois)
        self.z_bmi_age = z_score(self.imc, lms)

        # Poids / taille (basé sur la taille, pas l'âge)
        path = base / f'wfh_{sexe}_0_5.csv'
        if path.exists() and self.taille and self.poids:
            try:
                with open(path, newline='', encoding='utf-8') as f:
                    for row in csv.DictReader(f):
                        for key in ('Length', 'Height', 'length', 'height'):
                            if key in row and row[key] and abs(float(row[key]) - float(self.taille)) < 0.5:
                                self.z_poids_taille = z_score(self.poids, (float(row['L']), float(row['M']), float(row['S'])))
                                break
            except (ValueError, KeyError):
                pass

    def save(self, *args, **kwargs):
        self.calculer_z_scores()
        super().save(*args, **kwargs)


# ===========================================================================
# Tanner Garçon — parent + 2 sous-domaines
# ===========================================================================
class TannerGarcon(BaseModel):
    patient = models.ForeignKey(
        Patient, on_delete=models.CASCADE, related_name='tanner_garcon',
        verbose_name='Patient',
    )
    date_evaluation = models.DateField(verbose_name="Date d'évaluation")
    observations = models.TextField(blank=True, verbose_name='Observations')
    cree_par = models.ForeignKey(
        'utilisateur.Utilisateur', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        verbose_name='Créé par'
    )
    
    class Meta(BaseModel.Meta):
        verbose_name = 'Tanner — Garçon'
        verbose_name_plural = 'Tanner — Garçons'
        ordering = ['-date_evaluation', '-created_at']
        indexes = [models.Index(fields=['patient', '-date_evaluation'])]

    def __str__(self):
        return f"Tanner garçon — {self.patient.numero_patient} ({self.date_evaluation})"


class TannerGarconPoilsPubiens(BaseModel):
    tanner = models.OneToOneField(
        TannerGarcon, on_delete=models.CASCADE,
        related_name='poils_pubiens', verbose_name='Tanner garçon',
    )
    reponses = models.JSONField(
        default=dict, blank=True,
        help_text="Dict {stade: [codes des critères cochés]}.",
    )

    class Meta(BaseModel.Meta):
        verbose_name = 'Tanner garçon — Poils pubiens'
        verbose_name_plural = 'Tanner garçon — Poils pubiens'

    def __str__(self):
        return f"Poils pubiens — {self.tanner}"


class TannerGarconGenital(BaseModel):
    tanner = models.OneToOneField(
        TannerGarcon, on_delete=models.CASCADE,
        related_name='genital', verbose_name='Tanner garçon',
    )
    reponses = models.JSONField(default=dict, blank=True)

    class Meta(BaseModel.Meta):
        verbose_name = 'Tanner garçon — Génital'
        verbose_name_plural = 'Tanner garçon — Génital'

    def __str__(self):
        return f"Génital — {self.tanner}"


# ===========================================================================
# Tanner Fille — parent + 3 sous-domaines
# ===========================================================================
class TannerFille(BaseModel):
    patient = models.ForeignKey(
        Patient, on_delete=models.CASCADE, related_name='tanner_fille',
        verbose_name='Patient',
    )
    date_evaluation = models.DateField(verbose_name="Date d'évaluation")
    observations = models.TextField(blank=True, verbose_name='Observations')
    cree_par = models.ForeignKey(
        'utilisateur.Utilisateur', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        verbose_name='Créé par'
    )
    
    class Meta(BaseModel.Meta):
        verbose_name = 'Tanner — Fille'
        verbose_name_plural = 'Tanner — Filles'
        ordering = ['-date_evaluation', '-created_at']
        indexes = [models.Index(fields=['patient', '-date_evaluation'])]

    def __str__(self):
        return f"Tanner fille — {self.patient.numero_patient} ({self.date_evaluation})"


class TannerFillePoilsPubiens(BaseModel):
    tanner = models.OneToOneField(
        TannerFille, on_delete=models.CASCADE,
        related_name='poils_pubiens', verbose_name='Tanner fille',
    )
    reponses = models.JSONField(default=dict, blank=True)

    class Meta(BaseModel.Meta):
        verbose_name = 'Tanner fille — Poils pubiens'
        verbose_name_plural = 'Tanner fille — Poils pubiens'

    def __str__(self):
        return f"Poils pubiens — {self.tanner}"


class TannerFilleSeins(BaseModel):
    tanner = models.OneToOneField(
        TannerFille, on_delete=models.CASCADE,
        related_name='seins', verbose_name='Tanner fille',
    )
    reponses = models.JSONField(default=dict, blank=True)

    class Meta(BaseModel.Meta):
        verbose_name = 'Tanner fille — Seins'
        verbose_name_plural = 'Tanner fille — Seins'

    def __str__(self):
        return f"Seins — {self.tanner}"


class TannerFilleMenarche(BaseModel):
    tanner = models.OneToOneField(
        TannerFille, on_delete=models.CASCADE,
        related_name='menarche', verbose_name='Tanner fille',
    )
    menarche = models.CharField(
        max_length=8, choices=MENARCHE_CHOICES, default='non',
        verbose_name='Ménarche',
    )
    date_menarche = models.DateField(null=True, blank=True, verbose_name='Date de la ménarche')
    observations = models.TextField(blank=True, verbose_name='Observations')

    class Meta(BaseModel.Meta):
        verbose_name = 'Tanner fille — Ménarche'
        verbose_name_plural = 'Tanner fille — Ménarche'

    def __str__(self):
        return f"Ménarche — {self.tanner}"


