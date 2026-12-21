"""
Formulaires M10 — parcours (contexte patient).

Ces formulaires sont utilisés dans la fiche patient (`views_patient.py`).
Le patient est passé en paramètre `patient=` à l'instanciation, et ses
objets (visites, admissions, hospitalisations) sont filtrés en conséquence.
"""
from django import forms
from django.core.exceptions import ValidationError

from core.forms import BootstrapFormMixin
from referentiels.models import Chambre, Service, StatutLit
from consultations.models import Visite
from patients.models import Patient

from .models import (
    Admission, Deces, EpisodeATU, Hospitalisation,
    Lit, MouvementPatient, Sortie, Unite,
)


class EpisodeATUFormPatient(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = EpisodeATU
        fields = [
            'visite', 'patient_anonyme',
            'date_heure_arrivee', 'mode_arrivee', 'triage',
            'statut_episode', 'duree',
            'raison', 'action', 'decision',
            'enregistrement',
        ]
        widgets = {
            'date_heure_arrivee': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'raison': forms.Textarea(attrs={'rows': 3}),
            'action': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, patient=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.patient = patient
        self.fields['visite'].queryset = (
            Visite.objects.filter(patient=patient).order_by('-date', '-heure_debut')
            if patient else Visite.objects.none()
        )
        self.fields['visite'].required = False
        if patient and not self.instance.pk:
            # Nouveau : par défaut, non anonyme
            self.fields['patient_anonyme'].initial = False

    def clean(self):
        cleaned = super().clean()
        anonyme = cleaned.get('patient_anonyme', False)
        visite = cleaned.get('visite')
        if not anonyme and not visite:
            raise ValidationError(
                "Renseignez une visite OU cochez « Patient(e) non enregistré(e) »."
            )
        return cleaned


class AdmissionFormPatient(BootstrapFormMixin, forms.ModelForm):
    numero_admission = forms.CharField(
        label='Numéro admission', required=False,
        help_text='Laisser vide pour génération automatique.',
        widget=forms.TextInput(attrs={'placeholder': 'ADM-2026-000001'}),
    )

    class Meta:
        model = Admission
        fields = [
            'numero_admission', 'episode_atu', # Il manque encore le champ 'visite'
            'date_heure_admission',
            'service', 'unite', 'motif_admission',
            'type_admission',
            'id_medecin_demandeur', 'id_utilisateur_enregistreur',
        ]
        widgets = {
            'date_heure_admission': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'motif_admission': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, patient=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.patient = patient
        self.fields['service'].queryset = Service.objects.order_by('nom')
        self.fields['unite'].queryset = Unite.objects.select_related('service').order_by('service__nom', 'nom')
        self.fields['episode_atu'].required = False
        # Filtrer les épisodes ATU du patient
        self.fields['episode_atu'].queryset = (
            EpisodeATU.objects.filter(visite__patient=patient).order_by('-date_heure_arrivee')
            if patient else EpisodeATU.objects.none()
        )
        if self.instance and self.instance.pk:
            self.fields['numero_admission'].initial = self.instance.numero_admission

    def clean_numero_admission(self):
        val = (self.cleaned_data.get('numero_admission') or '').strip()
        if not val:
            return ''
        qs = Admission.all_objects.filter(numero_admission=val)
        if self.instance and self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise ValidationError("Ce numéro d'admission est déjà utilisé.")
        return val


class HospitalisationFormPatient(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Hospitalisation
        fields = [
            'admission', 'date_heure_entree',
            'service', 'chambre', 'lit', 'unite',
            'motif_hospitalisation', 'diagnostic_admission',
            'id_medecin_responsable', 'id_utilisateur_validateur',
        ]
        widgets = {
            'date_heure_entree': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'motif_hospitalisation': forms.Textarea(attrs={'rows': 3}),
            'diagnostic_admission': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, patient=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.patient = patient
        self.fields['service'].queryset = Service.objects.order_by('nom')
        self.fields['chambre'].queryset = Chambre.objects.select_related('service').order_by('service__nom', 'numero')
        self.fields['lit'].queryset = Lit.objects.select_related('service', 'chambre').order_by('service__nom', 'numero_lit')
        self.fields['unite'].queryset = Unite.objects.select_related('service').order_by('service__nom', 'nom')
        # Filtrer les admissions du patient
        self.fields['admission'].queryset = (
            Admission.objects.filter(patient=patient).order_by('-date_heure_admission')
            if patient else Admission.objects.none()
        )

    def clean(self):
        cleaned = super().clean()
        admission = cleaned.get('admission')
        if admission and not self.instance.pk:
            qs = Hospitalisation.objects.filter(
                admission=admission, date_heure_sortie__isnull=True,
            )
            if qs.exists():
                raise ValidationError(
                    "Cette admission a déjà une hospitalisation active. "
                    "Clôturez-la avant d'en créer une nouvelle."
                )
        return cleaned


class SortieFormPatient(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Sortie
        fields = [
            'hospitalisation', 'admission',
            'type_sortie', 'motif', 'note', 'diagnostic',
            'date_heure', 'id_medecin', 'engagement',
            'service_destinataire', 'document',
        ]
        widgets = {
            'date_heure': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'motif': forms.Textarea(attrs={'rows': 2}),
            'note': forms.Textarea(attrs={'rows': 2}),
            'diagnostic': forms.Textarea(attrs={'rows': 2}),
            'engagement': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, patient=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.patient = patient
        self.fields['hospitalisation'].queryset = (
            Hospitalisation.objects.filter(
                patient=patient, date_heure_sortie__isnull=True,
            ).order_by('-date_heure_entree')
            if patient else Hospitalisation.objects.none()
        )
        self.fields['hospitalisation'].required = False
        self.fields['admission'].queryset = (
            Admission.objects.filter(patient=patient).order_by('-date_heure_admission')
            if patient else Admission.objects.none()
        )
        self.fields['admission'].required = False
        self.fields['service_destinataire'].queryset = Service.objects.order_by('nom')


class DecesFormPatient(BootstrapFormMixin, forms.ModelForm):
    manoeuvres_choisies = forms.MultipleChoiceField(
        choices=[], required=False,
        widget=forms.CheckboxSelectMultiple,
        label='Manœuvres de réanimation effectuées',
    )

    class Meta:
        model = Deces
        fields = [
            'episode_atu', 'hospitalisation',
            'date_heure_deces',
            'cause_directe', 'cause_initiale', 'cause_associee', 'type_cause',
            'manoeuvres_choisies', 'manoeuvres_reanimation', 'duree_reanimation',
            'autopsie_demandee', 'autopsie_realisee', 'certificat_etabli',
            'id_medecin_constat', 'id_medecin_certificateur',
            'observations', 'enregistrement',
        ]
        widgets = {
            'date_heure_deces': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'cause_directe': forms.Textarea(attrs={'rows': 2}),
            'cause_initiale': forms.Textarea(attrs={'rows': 2}),
            'cause_associee': forms.Textarea(attrs={'rows': 2}),
            'manoeuvres_reanimation': forms.Textarea(attrs={'rows': 3}),
            'observations': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, patient=None, **kwargs):
        super().__init__(*args, **kwargs)
        from .constants import MANOEUVRE_REANIMATION_CHOICES
        self.patient = patient
        self.fields['manoeuvres_choisies'].choices = MANOEUVRE_REANIMATION_CHOICES
        self.fields['episode_atu'].queryset = (
            EpisodeATU.objects.filter(visite__patient=patient).order_by('-date_heure_arrivee')
            if patient else EpisodeATU.objects.none()
        )
        self.fields['episode_atu'].required = False
        self.fields['hospitalisation'].queryset = (
            Hospitalisation.objects.filter(patient=patient).order_by('-date_heure_entree')
            if patient else Hospitalisation.objects.none()
        )
        self.fields['hospitalisation'].required = False
        if self.instance and self.instance.pk:
            self.fields['manoeuvres_choisies'].initial = self.instance.manoeuvres_choisies or []

    def clean(self):
        cleaned = super().clean()
        if not cleaned.get('episode_atu') and not cleaned.get('hospitalisation'):
            raise ValidationError(
                "Un décès doit être lié à un épisode ATU ou à une hospitalisation."
            )
        return cleaned

