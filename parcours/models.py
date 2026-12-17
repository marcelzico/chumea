"""
Modèles M10 parcours — version remaniée.

Workflow : Patient → Visite → EpisodeATU → Admission → Hospitalisation → Sortie
Modèle transversal : Deces (documentation post-urgence ou hospitalière).
Lit est gardé dans parcours pour l'instant (déplacement futur).
Unite : référentiel d'unités fonctionnelles (dans parcours).
"""
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from core.models import BaseModel
from referentiels.models import Service, Chambre, StatutLit

from consultations.models import Visite
from . import constants


# ╔════════════════════════════════════════════════════════════╗
# ║  UNITE (référentiel local)                                 ║
# ╚════════════════════════════════════════════════════════════╝

class Unite(BaseModel):
    """Unité fonctionnelle d'un service (ex. Pédiatrie A, Réanimation néonatale)."""
    service = models.ForeignKey(
        Service, on_delete=models.CASCADE,
        related_name='unites', verbose_name='Service',
    )
    nom = models.CharField(max_length=128, verbose_name='Nom')
    code = models.CharField(max_length=32, blank=True, verbose_name='Code')
    description = models.TextField(blank=True, verbose_name='Description')

    class Meta(BaseModel.Meta):
        verbose_name = 'Unité'
        verbose_name_plural = 'Unités'
        ordering = ['service', 'nom']
        constraints = [
            models.UniqueConstraint(
                fields=['service', 'nom'],
                name='unique_unite_nom_par_service',
            ),
        ]

    def __str__(self):
        return f"{self.nom} ({self.service.nom})"


# ╔════════════════════════════════════════════════════════════╗
# ║  ÉPISODE ATU                                               ║
# ╚════════════════════════════════════════════════════════════╝

class EpisodeATU(BaseModel):
    visite = models.ForeignKey(
        Visite, on_delete=models.CASCADE,
        null=True, blank=True, related_name='episodes_atu',
        verbose_name='Visite',
    )
    patient_anonyme = models.BooleanField(
        default=False, verbose_name="Patient(e) non enregistré(e)",
    )
    date_heure_arrivee = models.DateTimeField(
        default=timezone.now, verbose_name="Date et heure d'arrivée",
    )
    mode_arrivee = models.CharField(
        max_length=32, choices=constants.MODE_ARRIVEE_CHOICES,
        blank=True, verbose_name="Mode d'arrivée",
    )
    triage = models.CharField(
        max_length=50, null=True, blank=True,
        choices=constants.TRIAGE_CHOICES, verbose_name='Triage',
    )
    statut_episode = models.CharField(
        max_length=32, choices=constants.STATUT_EPISODE_CHOICES,
        default='en_cours', verbose_name='Statut épisode',
    )
    date_heure_cloture = models.DateTimeField(
        null=True, blank=True, verbose_name='Date et heure de clôture',
    )
    duree = models.CharField(
        max_length=50, blank=True,
        verbose_name="Durée de séjour aux urgences",
        help_text="Saisie libre (ex. « 2h », « 30 min »).",
    )
    raison = models.TextField(
        blank=True, null=True,
        help_text="Raison ou diagnostic / signe d'appel d'urgence",
    )
    action = models.TextField(
        blank=True, null=True,
        help_text="Gestes de prise en charge effectués "
                  "(médicaments, doses, manœuvres, …)",
    )
    decision = models.CharField(
        max_length=50, choices=constants.DECISION_CHOICES,
        blank=True, null=True, verbose_name='Décision',
    )
    cree_par = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+', verbose_name='Créé par',
    )
    enregistrement = models.FileField(
        upload_to='parcours/atu/audio/%Y/%m/',
        blank=True, null=True,
        verbose_name="Enregistrement audio",
        help_text="Enregistrement audio de l'urgence (optionnel).",
    )

    class Meta(BaseModel.Meta):
        verbose_name = 'Épisode ATU'
        verbose_name_plural = 'Épisodes ATU'
        ordering = ['-date_heure_arrivee']
        indexes = [
            models.Index(fields=['visite', '-date_heure_arrivee']),
            models.Index(fields=['statut_episode']),
        ]

    def __str__(self):
        patient = self.visite.patient if self.visite else None
        if patient:
            return f"ATU {patient.numero_patient} — {self.date_heure_arrivee:%Y-%m-%d %H:%M}"
        return f"ATU (anonyme) — {self.date_heure_arrivee:%Y-%m-%d %H:%M}"

    @property
    def patient(self):
        """Patient effectif (via la visite). None si patient anonyme sans visite."""
        return self.visite.patient if self.visite else None

    @property
    def duree_calcul_automatique(self):
        """Durée calculée entre arrivée et clôture (None si non clôturé)."""
        if self.date_heure_cloture and self.date_heure_arrivee:
            return self.date_heure_cloture - self.date_heure_arrivee
        return None

    def clean(self):
        super().clean()
        if not self.patient_anonyme and not self.visite_id:
            raise ValidationError(
                "Une visite est obligatoire pour un patient identifié. "
                "Cochez « Patient(e) non enregistré(e) » si le patient est anonyme."
            )

    def clore(self):
        if self.statut_episode == 'cloture':
            return
        self.statut_episode = 'cloture'
        self.date_heure_cloture = timezone.now()
        self.save(update_fields=['statut_episode', 'date_heure_cloture', 'updated_at'])


# ╔════════════════════════════════════════════════════════════╗
# ║  ADMISSION (allégée)                                       ║
# ╚════════════════════════════════════════════════════════════╝

class Admission(BaseModel):
    numero_admission = models.CharField(
        max_length=32, unique=True, db_index=True,
        verbose_name='Numéro admission',
    )
    patient = models.ForeignKey(
        'patients.Patient', on_delete=models.CASCADE,
        related_name='admissions', verbose_name='Patient',
    )
    episode_atu = models.ForeignKey(
        EpisodeATU, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='admissions',
        verbose_name='Épisode ATU',
        help_text="Optionnel — laisser vide pour une admission directe (sans passage ATU).",
    )
    # diagnostic_initial = models.ForeignKey(
    #     'diagnostics.Diagnostic', on_delete=models.SET_NULL,
    #     null=True, blank=True, related_name='admissions_initiales',
    #     verbose_name='Diagnostic initial',
    # )
    date_heure_admission = models.DateTimeField(
        default=timezone.now, verbose_name="Date et heure d'admission",
    )
    date_heure_validation = models.DateTimeField(
        null=True, blank=True, verbose_name='Date et heure de validation',
    )
    id_utilisateur_enregistreur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+',
        verbose_name='Utilisateur enregistreur',
    )
    id_utilisateur_validateur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+',
        verbose_name='Utilisateur validateur',
    )
    service = models.ForeignKey(
        Service, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='admissions',
        verbose_name='Service',
    )
    unite = models.ForeignKey(
        Unite, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='admissions',
        verbose_name='Unité',
    )
    motif_admission = models.TextField(blank=True, verbose_name="Motif d'admission")
    type_admission = models.CharField(
        max_length=32, choices=constants.TYPE_ADMISSION_CHOICES,
        default='atu', verbose_name="Type d'admission",
    )
    id_medecin_demandeur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+',
        verbose_name='Médecin demandeur',
    )
    statut = models.CharField(
        max_length=32, choices=constants.STATUT_ADMISSION_CHOICES,
        default='brouillon', verbose_name='Statut',
    )

    class Meta(BaseModel.Meta):
        verbose_name = 'Admission'
        verbose_name_plural = 'Admissions'
        ordering = ['-date_heure_admission']
        indexes = [
            models.Index(fields=['patient', '-date_heure_admission']),
            models.Index(fields=['statut']),
            models.Index(fields=['numero_admission']),
        ]

    def __str__(self):
        return f"{self.numero_admission} — {self.patient.numero_patient}"

    @property
    def visite(self):
        """Visite liée (via EpisodeATU). None si admission directe sans ATU."""
        return self.episode_atu.visite if self.episode_atu_id else None

    def save(self, *args, **kwargs):
        if not self.numero_admission:
            year = timezone.now().year
            last = (
                Admission.all_objects
                .filter(numero_admission__startswith=f'ADM-{year}-')
                .order_by('-numero_admission')
                .values_list('numero_admission', flat=True)
                .first()
            )
            if last:
                try:
                    seq = int(last.split('-')[-1]) + 1
                except ValueError:
                    seq = 1
            else:
                seq = 1
            self.numero_admission = f'ADM-{year}-{seq:06d}'
        super().save(*args, **kwargs)

    def valider(self, utilisateur=None):
        if self.statut == 'valide':
            return
        self.statut = 'valide'
        self.date_heure_validation = timezone.now()
        if utilisateur is not None:
            self.id_utilisateur_validateur = utilisateur
        self.save(update_fields=['statut', 'date_heure_validation',
                                 'id_utilisateur_validateur', 'updated_at'])


# ╔════════════════════════════════════════════════════════════╗
# ║  LIT                                                       ║
# ╚════════════════════════════════════════════════════════════╝

class Lit(BaseModel):
    service = models.ForeignKey(
        Service, on_delete=models.CASCADE,
        related_name='lits', verbose_name='Service',
    )
    chambre = models.ForeignKey(
        Chambre, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='lits', verbose_name='Chambre',
    )
    numero_lit = models.CharField(max_length=32, verbose_name='Numéro de lit')
    statut = models.ForeignKey(
        StatutLit, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='lits', verbose_name='Statut',
    )

    class Meta(BaseModel.Meta):
        verbose_name = 'Lit'
        verbose_name_plural = 'Lits'
        ordering = ['service', 'chambre', 'numero_lit']
        constraints = [
            models.UniqueConstraint(
                fields=['service', 'chambre', 'numero_lit'],
                name='unique_lit_par_chambre',
            ),
        ]

    def __str__(self):
        return f"Lit {self.numero_lit} — {self.service.nom}"

    @property
    def patient_affecte(self):
        """Patient actuellement affecté (via hospitalisation active)."""
        hosp = self.hospitalisations.filter(date_heure_sortie__isnull=True).first()
        return hosp.patient if hosp else None

    @property
    def est_occupe(self):
        """True si une hospitalisation active référence ce lit."""
        return self.hospitalisations.filter(date_heure_sortie__isnull=True).exists()


# ╔════════════════════════════════════════════════════════════╗
# ║  HOSPITALISATION                                           ║
# ╚════════════════════════════════════════════════════════════╝

class Hospitalisation(BaseModel):
    admission = models.ForeignKey(
        Admission, on_delete=models.CASCADE,
        related_name='hospitalisations', verbose_name='Admission',
    )
    patient = models.ForeignKey(
        'patients.Patient', on_delete=models.CASCADE,
        related_name='hospitalisations', verbose_name='Patient',
    )
    date_heure_entree = models.DateTimeField(
        default=timezone.now, verbose_name="Date et heure d'entrée",
    )
    service = models.ForeignKey(
        Service, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='hospitalisations',
        verbose_name='Service',
    )
    chambre = models.ForeignKey(
        Chambre, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='hospitalisations',
        verbose_name='Chambre',
    )
    lit = models.ForeignKey(
        Lit, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='hospitalisations',
        verbose_name='Lit',
    )
    unite = models.ForeignKey(
        Unite, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='hospitalisations',
        verbose_name='Unité',
    )
    motif_hospitalisation = models.TextField(blank=True, verbose_name='Motif')
    diagnostic_admission = models.TextField(blank=True, verbose_name="Diagnostic d'admission")
    id_medecin_responsable = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+',
        verbose_name='Médecin responsable',
    )
    id_utilisateur_validateur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+',
        verbose_name='Utilisateur validateur',
    )
    date_heure_sortie = models.DateTimeField(
        null=True, blank=True, verbose_name='Date et heure de sortie',
    )

    class Meta(BaseModel.Meta):
        verbose_name = 'Hospitalisation'
        verbose_name_plural = 'Hospitalisations'
        ordering = ['-date_heure_entree']
        indexes = [
            models.Index(fields=['patient', '-date_heure_entree']),
            models.Index(fields=['service']),
            models.Index(fields=['lit']),
        ]

    def __str__(self):
        return f"Hosp. {self.patient.numero_patient} — {self.date_heure_entree:%Y-%m-%d}"

    def est_active(self):
        return self.date_heure_sortie is None

    @property
    def duree_sejour(self):
        fin = self.date_heure_sortie or timezone.now()
        return fin - self.date_heure_entree

    def clean(self):
        super().clean()
        # Au plus une hospitalisation active par admission
        if self.admission_id and self.date_heure_sortie is None:
            qs = Hospitalisation.objects.filter(
                admission_id=self.admission_id,
                date_heure_sortie__isnull=True,
            ).exclude(pk=self.pk)
            if qs.exists():
                raise ValidationError(
                    "Cette admission a déjà une hospitalisation active. "
                    "Clôturez-la avant d'en créer une nouvelle."
                )

    def sortir(self, utilisateur=None):
        """Clôture l'hospitalisation et libère le lit (si présent)."""
        if self.date_heure_sortie is not None:
            return
        self.date_heure_sortie = timezone.now()
        self.save(update_fields=['date_heure_sortie', 'updated_at'])
        if self.lit_id:
            self.lit.statut = self._statut_lit_libre()
            self.lit.save(update_fields=['statut', 'updated_at'])

    @staticmethod
    def _statut_lit_libre():
        return (
            StatutLit.objects.filter(statut='libre').first()
            or StatutLit.objects.filter(code='LIBRE').first()
        )


# ╔════════════════════════════════════════════════════════════╗
# ║  MOUVEMENT PATIENT                                         ║
# ╚════════════════════════════════════════════════════════════╝

class MouvementPatient(BaseModel):
    hospitalisation = models.ForeignKey(
        Hospitalisation, on_delete=models.CASCADE,
        related_name='mouvements', verbose_name='Hospitalisation',
    )
    type_mouvement = models.CharField(
        max_length=32, choices=constants.TYPE_MOUVEMENT_CHOICES,
        verbose_name='Type de mouvement',
    )
    ancien_service = models.ForeignKey(
        Service, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+', verbose_name='Ancien service',
    )
    ancienne_unite = models.ForeignKey(
        Unite, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+', verbose_name='Ancienne unité',
    )
    ancienne_chambre = models.ForeignKey(
        Chambre, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+', verbose_name='Ancienne chambre',
    )
    ancien_lit = models.ForeignKey(
        Lit, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+', verbose_name='Ancien lit',
    )
    nouveau_service = models.ForeignKey(
        Service, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+', verbose_name='Nouveau service',
    )
    nouvelle_unite = models.ForeignKey(
        Unite, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+', verbose_name='Nouvelle unité',
    )
    nouvelle_chambre = models.ForeignKey(
        Chambre, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+', verbose_name='Nouvelle chambre',
    )
    nouveau_lit = models.ForeignKey(
        Lit, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+', verbose_name='Nouveau lit',
    )
    motif = models.TextField(blank=True, verbose_name='Motif')
    date_heure = models.DateTimeField(default=timezone.now, verbose_name='Date et heure')
    id_utilisateur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+', verbose_name='Utilisateur',
    )

    class Meta(BaseModel.Meta):
        verbose_name = 'Mouvement patient'
        verbose_name_plural = 'Mouvements patient'
        ordering = ['-date_heure']

    def __str__(self):
        return f"{self.get_type_mouvement_display()} — {self.hospitalisation_id}"

    def save(self, *args, **kwargs):
        """Libère l'ancien lit et occupe le nouveau (si renseignés)."""
        super().save(*args, **kwargs)
        if self.ancien_lit_id:
            statut_libre = Hospitalisation._statut_lit_libre()
            if statut_libre:
                self.ancien_lit.statut = statut_libre
                self.ancien_lit.save(update_fields=['statut', 'updated_at'])
        if self.nouveau_lit_id:
            hosp = self.hospitalisation
            hosp.lit = self.nouveau_lit
            hosp.save(update_fields=['lit', 'updated_at'])
            statut_occupe = (
                StatutLit.objects.filter(statut='occupe').first()
                or StatutLit.objects.filter(code='OCCUPE').first()
            )
            if statut_occupe:
                self.nouveau_lit.statut = statut_occupe
                self.nouveau_lit.save(update_fields=['statut', 'updated_at'])


# ╔════════════════════════════════════════════════════════════╗
# ║  SORTIE                                                    ║
# ╚════════════════════════════════════════════════════════════╝

class Sortie(BaseModel):
    patient = models.ForeignKey(
        'patients.Patient', on_delete=models.CASCADE,
        related_name='sorties', verbose_name='Patient',
    )
    hospitalisation = models.ForeignKey(
        Hospitalisation, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='sorties', verbose_name='Hospitalisation',
    )
    admission = models.ForeignKey(
        Admission, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='sorties', verbose_name='Admission',
    )
    type_sortie = models.CharField(
        max_length=32, choices=constants.TYPE_SORTIE_CHOICES,
        verbose_name='Type de sortie',
    )
    motif = models.TextField(blank=True, verbose_name='Motif')
    note = models.TextField(blank=True, verbose_name='Note')
    diagnostic = models.TextField(blank=True, verbose_name='Diagnostic')
    date_heure = models.DateTimeField(default=timezone.now, verbose_name='Date et heure')
    id_medecin = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+', verbose_name='Médecin',
    )
    engagement = models.TextField(blank=True, verbose_name='Engagement')
    service_destinataire = models.ForeignKey(
        Service, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+', verbose_name='Service destinataire',
    )
    document = models.FileField(
        upload_to='parcours/sorties/%Y/%m/',
        blank=True, null=True,
        verbose_name='Document',
        help_text="Ex : lettre de décharge si le patient demande la sortie.",
    )

    class Meta(BaseModel.Meta):
        verbose_name = 'Sortie'
        verbose_name_plural = 'Sorties'
        ordering = ['-date_heure']

    def __str__(self):
        return f"Sortie {self.patient.numero_patient} — {self.get_type_sortie_display()}"

    def save(self, *args, **kwargs):
        """Clôture automatiquement l'hospitalisation liée si elle est encore active."""
        super().save(*args, **kwargs)
        if self.hospitalisation_id and self.hospitalisation.date_heure_sortie is None:
            self.hospitalisation.date_heure_sortie = self.date_heure
            self.hospitalisation.save(update_fields=['date_heure_sortie', 'updated_at'])
            if self.hospitalisation.lit_id:
                statut_libre = Hospitalisation._statut_lit_libre()
                if statut_libre:
                    self.hospitalisation.lit.statut = statut_libre
                    self.hospitalisation.lit.save(update_fields=['statut', 'updated_at'])


# ╔════════════════════════════════════════════════════════════╗
# ║  DÉCÈS                                                     ║
# ╚════════════════════════════════════════════════════════════╝

class Deces(BaseModel):
    patient = models.ForeignKey(
        'patients.Patient', on_delete=models.CASCADE,
        related_name='deces', verbose_name='Patient',
    )
    episode_atu = models.ForeignKey(
        EpisodeATU, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='deces', verbose_name='Épisode ATU',
    )
    hospitalisation = models.ForeignKey(
        Hospitalisation, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='deces', verbose_name='Hospitalisation',
    )
    date_heure_deces = models.DateTimeField(
        default=timezone.now, verbose_name='Date et heure du décès',
    )
    cause_directe = models.TextField(verbose_name='Cause directe du décès')
    cause_initiale = models.TextField(blank=True, verbose_name='Cause initiale (si connue)')
    cause_associee = models.TextField(blank=True, verbose_name='Causes associées')
    type_cause = models.CharField(
        max_length=32, choices=constants.CAUSE_DECES_CHOICES,
        blank=True, verbose_name='Type de cause',
    )
    manoeuvres_reanimation = models.TextField(
        blank=True,
        help_text="Description des manœuvres de réanimation effectuées "
                  "(RCP, intubation, …)",
    )
    manoeuvres_choisies = models.JSONField(
        default=list, blank=True,
        help_text="Liste des codes de manœuvres (MANOEUVRE_REANIMATION_CHOICES).",
    )
    duree_reanimation = models.CharField(
        max_length=50, blank=True, verbose_name='Durée de la réanimation',
    )
    autopsie_demandee = models.BooleanField(default=False, verbose_name='Autopsie demandée')
    autopsie_realisee = models.BooleanField(default=False, verbose_name='Autopsie réalisée')
    certificat_etabli = models.BooleanField(default=False, verbose_name='Certificat de décès établi')
    id_medecin_constat = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+',
        verbose_name='Médecin constatant',
    )
    id_medecin_certificateur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='+',
        verbose_name='Médecin certificateur',
    )
    observations = models.TextField(blank=True, verbose_name='Observations')
    enregistrement = models.FileField(
        upload_to='parcours/deces/audio/%Y/%m/',
        blank=True, null=True,
        verbose_name='Enregistrement audio (optionnel)',
    )

    class Meta(BaseModel.Meta):
        verbose_name = 'Décès'
        verbose_name_plural = 'Décès'
        ordering = ['-date_heure_deces']

    def __str__(self):
        return f"Décès {self.patient.numero_patient} — {self.date_heure_deces:%Y-%m-%d %H:%M}"

    def clean(self):
        super().clean()
        if not self.episode_atu_id and not self.hospitalisation_id:
            raise ValidationError(
                "Un décès doit être lié à un épisode ATU ou à une hospitalisation."
            )

