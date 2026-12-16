"""
Modèles de l'app obstetrique.
Grossesse (champs JSONField pour sérologie) et Accouchement (inchangé).
"""
from django.db import models

from core.models import BaseModel
from patients.models import Patient
from .constants import (
    CONCLUSION_GROSSESSE_CHOICES,
    LEUCORRHEE_COULEUR_CHOICES, LEUCORRHEE_ODEUR_CHOICES, LEUCORRHEE_QUANTITE_CHOICES,
    LIQUIDE_AMNIOTIQUE_ASPECT_CHOICES, LIQUIDE_AMNIOTIQUE_ODEUR_CHOICES,
    LIQUIDE_AMNIOTIQUE_QUANTITE_CHOICES,
    VOIE_ACCOUCHEMENT_CHOICES, MODE_ACCOUCHEMENT_CHOICES,
    TERME_CHOICES, TROPHIE_CHOICES, PRESENTATION_CHOICES,
)


class Grossesse(BaseModel):
    patient = models.OneToOneField(
        Patient, on_delete=models.CASCADE, related_name='grossesses',
        verbose_name='Patient',
    )

    # Antécédents obstétricaux
    gravida = models.PositiveSmallIntegerField(null=True, blank=True, verbose_name='Gravida')
    parite = models.PositiveSmallIntegerField(null=True, blank=True, verbose_name='Parité')
    avortement = models.PositiveSmallIntegerField(null=True, blank=True, verbose_name="Nombre d'avortements")
    nombre_enfant = models.PositiveSmallIntegerField(null=True, blank=True, verbose_name="Nombre d'enfants vivants")

    # CPN
    cpn_debut = models.DateField(null=True, blank=True, verbose_name='Date de début CPN')
    cpn_debut_approximative = models.BooleanField(
        default=False, verbose_name='Date approximative',
        help_text="Cocher si la date de début CPN est approximative.",
    )
    cpn_nombre = models.PositiveSmallIntegerField(null=True, blank=True, verbose_name='Nombre de CPN')
    cpn_rythme = models.CharField(max_length=64, blank=True, verbose_name='Rythme CPN')
    cpn_lieu = models.CharField(max_length=255, blank=True, verbose_name='Lieu CPN')

    # VAT
    vat_nombre = models.PositiveSmallIntegerField(null=True, blank=True, verbose_name='Nombre de VAT')

    # Sérologie (JSON : dict {item_code: bool} / {item_code: 'positif'|'negatif'|'inconnu'})
    serologie_faite = models.JSONField(
        default=dict, blank=True,
        verbose_name='Sérologies faites',
        help_text="Dictionnaire {item_code: true/false} pour chaque item de sérologie.",
    )
    serologie_resultat = models.JSONField(
        default=dict, blank=True,
        verbose_name='Résultats sérologies',
        help_text="Dictionnaire {item_code: 'positif'|'negatif'|'inconnu'}.",
    )

    # Échographie
    echographie_nombre = models.PositiveSmallIntegerField(null=True, blank=True, verbose_name="Nombre d'échographies")
    echographie_resultat = models.TextField(blank=True, verbose_name='Résultat échographie')

    # Pathologie / leucorrhée
    pathologie_grossesse = models.TextField(blank=True, verbose_name='Pathologie de la grossesse')
    leucorrhee_couleur = models.CharField(
        max_length=32, choices=LEUCORRHEE_COULEUR_CHOICES, blank=True,
        verbose_name='Leucorrhée — couleur',
    )
    leucorrhee_odeur = models.CharField(
        max_length=32, choices=LEUCORRHEE_ODEUR_CHOICES, blank=True,
        verbose_name='Leucorrhée — odeur',
    )
    leucorrhee_quantite = models.CharField(
        max_length=32, choices=LEUCORRHEE_QUANTITE_CHOICES, blank=True,
        verbose_name='Leucorrhée — quantité',
    )
    leucorrhee_traitee = models.BooleanField(default=False, verbose_name='Leucorrhée traitée')

    # FAF (fer + acide folique)
    prise_faf = models.BooleanField(default=False, verbose_name='Prise FAF')
    duree_faf_mois = models.PositiveSmallIntegerField(
        null=True, blank=True, verbose_name='Durée FAF (mois)',
    )

    # Prises diverses
    prise_medicament = models.TextField(blank=True, verbose_name='Prise de médicaments')
    prise_tabac = models.BooleanField(default=False, verbose_name='Prise de tabac')
    prise_alcool = models.BooleanField(default=False, verbose_name='Prise d\'alcool')
    prise_decoction = models.BooleanField(default=False, verbose_name='Prise de décoction')

    note_grossesse = models.TextField(blank=True, verbose_name='Notes')
    conclusion = models.CharField(
        max_length=32, choices=CONCLUSION_GROSSESSE_CHOICES, blank=True,
        verbose_name='Conclusion',
    )
    cree_par = models.ForeignKey(
        'utilisateur.Utilisateur', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        verbose_name='Créé par'
    )
    class Meta(BaseModel.Meta):
        verbose_name = 'Grossesse'
        verbose_name_plural = 'Grossesses'
        ordering = ['-created_at']
        indexes = [models.Index(fields=['patient', '-created_at'])]

    def __str__(self):
        return f"Grossesse — {self.patient.numero_patient} ({self.patient.nom_complet})"


class Accouchement(BaseModel):
    patient = models.ForeignKey(
        Patient, on_delete=models.CASCADE, related_name='accouchements',
        verbose_name='Patient',
    )
    lieu = models.CharField(max_length=255, blank=True, verbose_name='Lieu')
    travail_duree = models.CharField(max_length=64, blank=True, verbose_name='Durée du travail')
    poussee_duree = models.CharField(max_length=64, blank=True, verbose_name='Durée de la poussée')

    la_aspect = models.CharField(
        max_length=32, choices=LIQUIDE_AMNIOTIQUE_ASPECT_CHOICES, blank=True,
        verbose_name='LA — aspect',
    )
    la_odeur = models.CharField(
        max_length=32, choices=LIQUIDE_AMNIOTIQUE_ODEUR_CHOICES, blank=True,
        verbose_name='LA — odeur',
    )
    la_quantite = models.CharField(
        max_length=32, choices=LIQUIDE_AMNIOTIQUE_QUANTITE_CHOICES, blank=True,
        verbose_name='LA — quantité',
    )

    voie = models.CharField(
        max_length=32, choices=VOIE_ACCOUCHEMENT_CHOICES, blank=True, verbose_name='Voie',
    )
    cri = models.BooleanField(null=True, blank=True, verbose_name='Cri à la naissance')
    asphyxie = models.BooleanField(null=True, blank=True, verbose_name='Asphyxie')
    reanimation = models.BooleanField(null=True, blank=True, verbose_name='Réanimation')
    reanimation_duree = models.CharField(max_length=64, blank=True, verbose_name='Durée de réanimation')
    mode_accouchement = models.CharField(
        max_length=32, choices=MODE_ACCOUCHEMENT_CHOICES, blank=True,
        verbose_name="Mode d'accouchement",
    )

    apgar_indice = models.PositiveSmallIntegerField(null=True, blank=True, verbose_name='Indice APGAR')
    terme = models.CharField(max_length=32, choices=TERME_CHOICES, blank=True, verbose_name='Terme')
    poids_naissance = models.PositiveIntegerField(null=True, blank=True, verbose_name='Poids à la naissance (g)')
    trophie = models.CharField(max_length=32, choices=TROPHIE_CHOICES, blank=True, verbose_name='Trophie')
    presentation = models.CharField(max_length=32, choices=PRESENTATION_CHOICES, blank=True, verbose_name='Présentation')
    observations = models.TextField(blank=True, verbose_name='Observations')
    cree_par = models.ForeignKey(
        'utilisateur.Utilisateur', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        verbose_name='Créé par'
    )
    
    class Meta(BaseModel.Meta):
        verbose_name = 'Accouchement'
        verbose_name_plural = 'Accouchements'
        ordering = ['-created_at']
        indexes = [models.Index(fields=['patient', '-created_at'])]

    def __str__(self):
        return f"Accouchement — {self.patient.numero_patient} ({self.patient.nom_complet})"
    

