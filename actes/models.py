"""
Modèles M11 — app actes (version remaniée).

Deux blocs :
- Examens : 8 modèles (2 prescriptions + 2 items + 2 résultats + 2 prélèvements)
  → duplication Consultation / Admission pour gérer proprement les FK.
- Traitement : 6 modèles (PrescriptionTraitement, TraitementItemTemplate,
  TraitementItemInstance, Protocole, ProtocoleItem, SuiviTraitement).
"""
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from core.models import BaseModel

from . import constants


# ╔════════════════════════════════════════════════════════════╗
# ║  BLOC EXAMENS — PRESCRIPTIONS                              ║
# ╚════════════════════════════════════════════════════════════╝

class AbstractPrescriptionExamen(BaseModel):
    """Champs communs aux deux prescriptions d'examen."""

    patient = models.ForeignKey(
        'patients.Patient', on_delete=models.CASCADE,
        related_name='%(class)s_set', verbose_name='Patient',
    )
    type_examen = models.CharField(
        max_length=32, choices=constants.TYPE_EXAMEN_CHOICES,
        verbose_name="Type d'examen",
    )
    indication = models.CharField(
        max_length=255, verbose_name='Indication',
        help_text="Pourquoi l'examen est prescrit (ex. suspicion d'anémie).",
    )
    date_heure_prescription = models.DateTimeField(
        default=timezone.now, verbose_name='Date et heure de prescription',
    )
    id_prescripteur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+', verbose_name='Prescripteur',
    )
    service_destinataire = models.ForeignKey(
        'referentiels.Service', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+',
        verbose_name='Service destinataire',
    )
    statut = models.CharField(
        max_length=32, choices=constants.STATUT_EXAMEN_CHOICES,
        default='prescrit', verbose_name='Statut',
    )
    urgent = models.BooleanField(default=False, verbose_name='Urgent')
    livre = models.BooleanField(
        default=False, verbose_name='Livré',
        help_text="La prescription a-t-elle été remise au patient ?",
    )
    document_associe = models.FileField(
        upload_to='actes/examens/%Y/%m/', blank=True, null=True,
        verbose_name='Document associé',
    )

    class Meta:
        abstract = True
        ordering = ['-date_heure_prescription']
        indexes = [
            models.Index(fields=['patient', '-date_heure_prescription']),
            models.Index(fields=['statut']),
            models.Index(fields=['type_examen']),
        ]

    def __str__(self):
        return f"{self.get_type_examen_display()} — {self.patient.numero_patient}"


class PrescriptionExamenConsultation(AbstractPrescriptionExamen):
    """Prescription d'examen liée à une consultation ou un ATU."""
    visite = models.ForeignKey(
        'consultations.Visite', on_delete=models.CASCADE,
        related_name='prescriptions_examens', verbose_name='Visite',
    )
    episode_atu = models.ForeignKey(
        'parcours.EpisodeATU', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='prescriptions_examens_consultation',
        verbose_name='Épisode ATU (optionnel)',
    )

    class Meta(AbstractPrescriptionExamen.Meta):
        verbose_name = "Prescription d'examen (consultation)"
        verbose_name_plural = "Prescriptions d'examen (consultation)"


class PrescriptionExamenAdmission(AbstractPrescriptionExamen):
    """Prescription d'examen liée à une admission ou une hospitalisation."""
    admission = models.ForeignKey(
        'parcours.Admission', on_delete=models.CASCADE,
        related_name='prescriptions_examens', verbose_name='Admission',
    )
    hospitalisation = models.ForeignKey(
        'parcours.Hospitalisation', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='prescriptions_examens',
        verbose_name='Hospitalisation (optionnelle)',
    )

    class Meta(AbstractPrescriptionExamen.Meta):
        verbose_name = "Prescription d'examen (admission)"
        verbose_name_plural = "Prescriptions d'examen (admission)"


# ╔════════════════════════════════════════════════════════════╗
# ║  BLOC EXAMENS — ITEMS                                      ║
# ╚════════════════════════════════════════════════════════════╝

class AbstractExamenItem(BaseModel):
    """Champs communs aux deux types d'items d'examen."""

    nom = models.CharField(max_length=255, verbose_name='Nom')
    description = models.TextField(
        blank=True, verbose_name='Description',
        help_text="Conditions de prélèvement (à jeun, etc.) ou tout détail utile.",
    )

    class Meta:
        abstract = True
        ordering = ['nom']

    def __str__(self):
        return self.nom

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Auto-création d'un ExamenItemResultat vide (si type_examen ∈ biologie/microbiologie)
        # Ou pour tous types (imagerie → compte-rendu dans le résultat)
        self._creer_resultat_si_absent()

    def _creer_resultat_si_absent(self):
        raise NotImplementedError


class ExamenItemConsultation(AbstractExamenItem):
    prescription = models.ForeignKey(
        PrescriptionExamenConsultation, on_delete=models.CASCADE,
        related_name='items', verbose_name='Prescription',
    )

    class Meta(AbstractExamenItem.Meta):
        verbose_name = "Item d'examen (consultation)"
        verbose_name_plural = "Items d'examen (consultation)"
        constraints = [
            models.UniqueConstraint(
                fields=['prescription', 'nom'],
                name='unique_item_examen_consultation',
            ),
        ]

    def _creer_resultat_si_absent(self):
        ExamenItemResultatConsultation.objects.get_or_create(examen_item=self)


class ExamenItemAdmission(AbstractExamenItem):
    prescription = models.ForeignKey(
        PrescriptionExamenAdmission, on_delete=models.CASCADE,
        related_name='items', verbose_name='Prescription',
    )

    class Meta(AbstractExamenItem.Meta):
        verbose_name = "Item d'examen (admission)"
        verbose_name_plural = "Items d'examen (admission)"
        constraints = [
            models.UniqueConstraint(
                fields=['prescription', 'nom'],
                name='unique_item_examen_admission',
            ),
        ]

    def _creer_resultat_si_absent(self):
        ExamenItemResultatAdmission.objects.get_or_create(examen_item=self)


# ╔════════════════════════════════════════════════════════════╗
# ║  BLOC EXAMENS — RÉSULTATS                                  ║
# ╚════════════════════════════════════════════════════════════╝

class AbstractExamenItemResultat(BaseModel):
    """Champs communs aux deux types de résultats."""

    valeur = models.CharField(
        max_length=255, blank=True, verbose_name='Valeur',
        help_text="Résultat texte ou numérique. Pour imagerie : compte-rendu.",
    )
    valeurs_reference = models.CharField(
        max_length=255, blank=True, verbose_name='Valeurs de référence',
    )
    interpretation = models.CharField(
        max_length=32, choices=constants.INTERPRETATION_CHOICES,
        blank=True, verbose_name='Interprétation',
    )
    conclusion = models.TextField(blank=True, verbose_name='Conclusion')
    date_resultat = models.DateTimeField(
        null=True, blank=True, verbose_name='Date du résultat',
    )
    resultat_provisoire = models.BooleanField(
        default=False, verbose_name='Résultat provisoire',
    )
    id_professionnel_validateur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+',
        verbose_name='Professionnel validateur',
    )
    date_validation = models.DateTimeField(
        null=True, blank=True, verbose_name='Date de validation',
    )
    document_associe = models.FileField(
        upload_to='actes/resultats/%Y/%m/', blank=True, null=True,
        verbose_name='Document associé (compte-rendu scanné)',
    )

    class Meta:
        abstract = True

    def __str__(self):
        return f"Résultat {self.examen_item_id}"


class ExamenItemResultatConsultation(AbstractExamenItemResultat):
    examen_item = models.OneToOneField(
        ExamenItemConsultation, on_delete=models.CASCADE,
        related_name='resultat', verbose_name="Item d'examen",
    )

    class Meta(AbstractExamenItemResultat.Meta):
        verbose_name = 'Résultat (consultation)'
        verbose_name_plural = 'Résultats (consultation)'


class ExamenItemResultatAdmission(AbstractExamenItemResultat):
    examen_item = models.OneToOneField(
        ExamenItemAdmission, on_delete=models.CASCADE,
        related_name='resultat', verbose_name="Item d'examen",
    )

    class Meta(AbstractExamenItemResultat.Meta):
        verbose_name = 'Résultat (admission)'
        verbose_name_plural = 'Résultats (admission)'


# ╔════════════════════════════════════════════════════════════╗
# ║  BLOC EXAMENS — PRÉLÈVEMENTS                               ║
# ╚════════════════════════════════════════════════════════════╝

class AbstractPrelevementExamen(BaseModel):
    """Champs communs aux deux types de prélèvements."""

    type_prelevement = models.CharField(
        max_length=32, choices=constants.TYPE_PRELEVEMENT_CHOICES,
        verbose_name='Type de prélèvement',
    )
    date_heure = models.DateTimeField(
        default=timezone.now, verbose_name='Date et heure',
    )
    id_professionnel = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+',
        verbose_name='Professionnel',
    )
    notes = models.TextField(blank=True, verbose_name='Notes')

    class Meta:
        abstract = True
        ordering = ['-date_heure']

    def __str__(self):
        return f"{self.get_type_prelevement_display()} — {self.date_heure:%Y-%m-%d %H:%M}"


class PrelevementExamenConsultation(AbstractPrelevementExamen):
    prescription = models.ForeignKey(
        PrescriptionExamenConsultation, on_delete=models.CASCADE,
        related_name='prelevements', verbose_name='Prescription',
    )

    class Meta(AbstractPrelevementExamen.Meta):
        verbose_name = 'Prélèvement (consultation)'
        verbose_name_plural = 'Prélèvements (consultation)'


class PrelevementExamenAdmission(AbstractPrelevementExamen):
    prescription = models.ForeignKey(
        PrescriptionExamenAdmission, on_delete=models.CASCADE,
        related_name='prelevements', verbose_name='Prescription',
    )

    class Meta(AbstractPrelevementExamen.Meta):
        verbose_name = 'Prélèvement (admission)'
        verbose_name_plural = 'Prélèvements (admission)'


# ╔════════════════════════════════════════════════════════════╗
# ║  BLOC TRAITEMENT — PRESCRIPTION                            ║
# ╚════════════════════════════════════════════════════════════╝

class PrescriptionTraitement(BaseModel):
    """Prescription de traitement (remplace l'ancien `Prescription`)."""
    patient = models.ForeignKey(
        'patients.Patient', on_delete=models.CASCADE,
        related_name='prescriptions_traitement', verbose_name='Patient',
    )
    visite = models.ForeignKey(
        'consultations.Visite', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='prescriptions_traitement',
        verbose_name='Visite (optionnelle)',
    )
    episode_atu = models.ForeignKey(
        'parcours.EpisodeATU', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='prescriptions_traitement',
        verbose_name='Épisode ATU (optionnel)',
    )
    admission = models.ForeignKey(
        'parcours.Admission', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='prescriptions_traitement',
        verbose_name='Admission (optionnelle)',
    )
    hospitalisation = models.ForeignKey(
        'parcours.Hospitalisation', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='prescriptions_traitement',
        verbose_name='Hospitalisation (optionnelle)',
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
    indication = models.TextField(blank=True, verbose_name='Indication')
    notes_cliniques = models.TextField(blank=True, verbose_name='Notes cliniques')
    protocole_source = models.ForeignKey(
        'actes.Protocole', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='prescriptions_generees',
        verbose_name='Protocole source',
    )

    class Meta(BaseModel.Meta):
        verbose_name = 'Prescription de traitement'
        verbose_name_plural = 'Prescriptions de traitement'
        ordering = ['-date_heure']
        indexes = [
            models.Index(fields=['patient', '-date_heure']),
        ]

    def __str__(self):
        return f"Prescription v{self.version} — {self.patient.numero_patient}"

    def clean(self):
        super().clean()
        contextes = [self.visite, self.episode_atu, self.admission, self.hospitalisation]
        if sum(1 for c in contextes if c) == 0:
            raise ValidationError(
                "Renseigner au moins un contexte (visite, ATU, admission ou hospitalisation)."
            )
        # Cohérence : si episode_atu est renseigné, la visite doit correspondre
        if self.episode_atu and self.visite and self.episode_atu.visite_id != self.visite_id:
            raise ValidationError(
                "La visite ne correspond pas à l'épisode ATU."
            )


# ╔════════════════════════════════════════════════════════════╗
# ║  BLOC TRAITEMENT — TEMPLATES                               ║
# ╚════════════════════════════════════════════════════════════╝

class TraitementItemTemplate(BaseModel):
    """Template de traitement (bibliothèque réutilisable)."""
    nom = models.CharField(max_length=255, verbose_name='Nom')
    type = models.CharField(
        max_length=32, choices=constants.TYPE_PRESCRIPTION_CHOICES,
        default='medicament', verbose_name='Type',
    )
    forme_galenique = models.CharField(
        max_length=32, choices=constants.FORME_GALENIQUE_CHOICES,
        blank=True, verbose_name='Forme galénique',
    )
    dosage = models.CharField(max_length=128, blank=True, verbose_name='Dosage')
    administration_route = models.CharField(
        max_length=32, choices=constants.ADMINISTRATION_ROUTE_CHOICES,
        blank=True, verbose_name="Voie d'administration",
    )
    frequence_code = models.CharField(
        max_length=32, choices=constants.FREQUENCE_CODE_CHOICES,
        blank=True, verbose_name='Fréquence (code)',
    )
    frequence = models.CharField(max_length=128, blank=True, verbose_name='Fréquence (libre)')
    duree = models.CharField(max_length=64, blank=True, verbose_name='Durée')
    instructions = models.TextField(blank=True, verbose_name='Instructions')
    categorie = models.CharField(
        max_length=32, choices=constants.CATEGORIE_PROTOCOLE_CHOICES,
        default='general', verbose_name='Catégorie',
    )
    version = models.PositiveIntegerField(default=1, verbose_name='Version')
    est_actif = models.BooleanField(default=True, verbose_name='Actif')
    est_par_defaut = models.BooleanField(default=False, verbose_name='Par défaut')

    class Meta(BaseModel.Meta):
        verbose_name = 'Template de traitement'
        verbose_name_plural = 'Templates de traitement'
        ordering = ['categorie', 'nom', '-version']
        constraints = [
            models.UniqueConstraint(
                fields=['nom', 'version'],
                name='unique_traitement_template_version',
            ),
        ]

    def __str__(self):
        return f"{self.nom} v{self.version}"


# ╔════════════════════════════════════════════════════════════╗
# ║  BLOC TRAITEMENT — PROTOCOLES                              ║
# ╚════════════════════════════════════════════════════════════╝

class Protocole(BaseModel):
    """Gabarit : ensemble de templates de traitement (ex. « Paludisme simple »)."""
    nom = models.CharField(max_length=255, verbose_name='Nom')
    description = models.TextField(blank=True, verbose_name='Description')
    categorie = models.CharField(
        max_length=32, choices=constants.CATEGORIE_PROTOCOLE_CHOICES,
        default='general', verbose_name='Catégorie',
    )
    est_actif = models.BooleanField(default=True, verbose_name='Actif')

    class Meta(BaseModel.Meta):
        verbose_name = 'Protocole'
        verbose_name_plural = 'Protocoles'
        ordering = ['categorie', 'nom']

    def __str__(self):
        return f"[{self.get_categorie_display()}] {self.nom}"


class ProtocoleItem(BaseModel):
    """Ligne de protocole — relie un Protocole à un TraitementItemTemplate."""
    protocole = models.ForeignKey(
        Protocole, on_delete=models.CASCADE,
        related_name='items', verbose_name='Protocole',
    )
    template = models.ForeignKey(
        TraitementItemTemplate, on_delete=models.CASCADE,
        related_name='protocoles', verbose_name='Template',
    )
    ordre = models.PositiveIntegerField(default=0, verbose_name='Ordre')
    ajustable = models.BooleanField(
        default=True, verbose_name='Ajustable',
        help_text="Le médecin peut ajuster (dose, durée) cet item après génération.",
    )

    class Meta(BaseModel.Meta):
        verbose_name = 'Item de protocole'
        verbose_name_plural = 'Items de protocole'
        ordering = ['protocole', 'ordre']
        constraints = [
            models.UniqueConstraint(
                fields=['protocole', 'template'],
                name='unique_protocole_template',
            ),
        ]

    def __str__(self):
        return f"{self.protocole.nom} → {self.template.nom}"


# ╔════════════════════════════════════════════════════════════╗
# ║  BLOC TRAITEMENT — INSTANCES                               ║
# ╚════════════════════════════════════════════════════════════╝

class TraitementItemInstance(BaseModel):
    """Instance d'un item de traitement prescrit à un patient."""
    prescription = models.ForeignKey(
        PrescriptionTraitement, on_delete=models.CASCADE,
        related_name='items', verbose_name='Prescription',
    )
    template_source = models.ForeignKey(
        TraitementItemTemplate, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='instances',
        verbose_name='Template source',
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
    frequence_code = models.CharField(
        max_length=32, choices=constants.FREQUENCE_CODE_CHOICES,
        blank=True, verbose_name='Fréquence (code)',
    )
    frequence = models.CharField(max_length=128, blank=True, verbose_name='Fréquence (libre)')
    duree = models.CharField(max_length=64, blank=True, verbose_name='Durée')
    quantite = models.CharField(max_length=64, blank=True, verbose_name='Quantité')
    date_debut = models.DateTimeField(null=True, blank=True, verbose_name='Date de début')
    date_fin = models.DateTimeField(null=True, blank=True, verbose_name='Date de fin')
    instructions = models.TextField(blank=True, verbose_name='Instructions')
    symptomatique = models.BooleanField(default=False, verbose_name='Symptomatique')
    etiologique = models.BooleanField(default=False, verbose_name='Étiologique')

    class Meta(BaseModel.Meta):
        verbose_name = 'Item de traitement (instance)'
        verbose_name_plural = 'Items de traitement (instances)'
        ordering = ['prescription', 'nom']
        constraints = [
            models.UniqueConstraint(
                fields=['prescription', 'nom'],
                name='unique_traitement_item_instance',
            ),
        ]

    def __str__(self):
        return f"{self.nom} — {self.prescription_id}"


# ╔════════════════════════════════════════════════════════════╗
# ║  BLOC TRAITEMENT — SUIVI                                   ║
# ╚════════════════════════════════════════════════════════════╝

class SuiviTraitement(BaseModel):
    """Suivi d'observance / surveillance d'un item de traitement."""
    item_instance = models.ForeignKey(
        TraitementItemInstance, on_delete=models.CASCADE,
        related_name='suivis', verbose_name='Item de traitement',
    )
    type_suivi = models.CharField(
        max_length=32, choices=constants.TYPE_SUIVI_CHOICES,
        default='prise_orale', verbose_name='Type de suivi',
    )
    date_heure_prevue = models.DateTimeField(
        verbose_name='Date et heure prévues',
    )
    date_heure_effective = models.DateTimeField(
        null=True, blank=True, verbose_name='Date et heure effectives',
    )
    pris = models.BooleanField(default=False, verbose_name='Pris')
    id_professionnel = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+',
        verbose_name='Professionnel',
    )
    notes = models.TextField(blank=True, verbose_name='Notes')
    effet_indesirable = models.TextField(blank=True, verbose_name='Effet indésirable')

    class Meta(BaseModel.Meta):
        verbose_name = 'Suivi de traitement'
        verbose_name_plural = 'Suivis de traitement'
        ordering = ['-date_heure_prevue']
        indexes = [
            models.Index(fields=['item_instance', '-date_heure_prevue']),
        ]

    def __str__(self):
        return f"Suivi {self.item_instance.nom} — {self.date_heure_prevue:%Y-%m-%d %H:%M}"


