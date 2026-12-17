"""
Formulaires M11 — diagnostics (contexte patient).

Le patient est passé en paramètre `patient=` à l'instanciation.
Les visites / admissions / hospitalisations sont filtrées sur ce patient.
"""
from django import forms
from django.core.exceptions import ValidationError

from core.forms import BootstrapFormMixin
from consultations.models import Visite
from parcours.models import Admission, EpisodeATU, Hospitalisation

from .models import DiagnosticAdmission, DiagnosticConsultation


class DiagnosticConsultationFormPatient(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = DiagnosticConsultation
        fields = [
            'visite', 'episode_atu', 'observation',
            'problem_libelle', 'type', 'libelle', 'code_cim',
            'date_diagnostic', 'id_auteur', 'statut',
        ]
        widgets = {
            'date_diagnostic': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }

    def __init__(self, *args, patient=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.patient = patient
        if patient:
            self.fields['visite'].queryset = Visite.objects.filter(patient=patient).order_by('-date_heure')
            self.fields['episode_atu'].queryset = EpisodeATU.objects.filter(visite__patient=patient).order_by('-date_heure_arrivee')
        else:
            self.fields['visite'].queryset = Visite.objects.none()
            self.fields['episode_atu'].queryset = EpisodeATU.objects.none()
        self.fields['episode_atu'].required = False

    def clean(self):
        cleaned = super().clean()
        visite = cleaned.get('visite')
        episode_atu = cleaned.get('episode_atu')
        if episode_atu and visite and episode_atu.visite_id != visite.pk:
            raise ValidationError("L'épisode ATU ne correspond pas à la visite sélectionnée.")
        return cleaned


class DiagnosticAdmissionFormPatient(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = DiagnosticAdmission
        fields = [
            'admission', 'hospitalisation', 'observation',
            'version', 'problem_libelle', 'type', 'libelle', 'code_cim',
            'date_diagnostic', 'id_auteur', 'statut',
        ]
        widgets = {
            'date_diagnostic': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }

    def __init__(self, *args, patient=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.patient = patient
        if patient:
            self.fields['admission'].queryset = Admission.objects.filter(patient=patient).order_by('-date_heure_admission')
            self.fields['hospitalisation'].queryset = Hospitalisation.objects.filter(patient=patient).order_by('-date_heure_entree')
        else:
            self.fields['admission'].queryset = Admission.objects.none()
            self.fields['hospitalisation'].queryset = Hospitalisation.objects.none()
        self.fields['hospitalisation'].required = False

    def clean(self):
        cleaned = super().clean()
        admission = cleaned.get('admission')
        hospitalisation = cleaned.get('hospitalisation')
        if hospitalisation and admission and hospitalisation.admission_id != admission.pk:
            raise ValidationError("L'hospitalisation ne correspond pas à l'admission sélectionnée.")
        return cleaned


