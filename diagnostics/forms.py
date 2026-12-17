"""
Formulaires M11 — diagnostics (contexte global).

Deux formulaires principaux :
- DiagnosticConsultationForm : lié à une Visite (+ EpisodeATU optionnel)
- DiagnosticAdmissionForm    : lié à une Admission (+ Hospitalisation optionnelle)

Pas de formset inline — les diagnostics ne se gèrent pas en inline.
"""
from django import forms
from django.core.exceptions import ValidationError

from core.forms import BootstrapFormMixin
from patients.models import Patient
from consultations.models import Visite
from parcours.models import Admission, EpisodeATU, Hospitalisation

from .models import DiagnosticAdmission, DiagnosticConsultation


# ╔════════════════════════════════════════════════════════════╗
# ║  DIAGNOSTIC CONSULTATION                                   ║
# ╚════════════════════════════════════════════════════════════╝

class DiagnosticConsultationForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = DiagnosticConsultation
        fields = [
            'patient', 'visite', 'episode_atu', 'observation',
            'problem_libelle', 'type', 'libelle', 'code_cim',
            'date_diagnostic', 'id_auteur', 'statut',
        ]
        widgets = {
            'date_diagnostic': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['patient'].queryset = Patient.objects.order_by('nom', 'prenom')
        self.fields['visite'].queryset = Visite.objects.select_related('patient').order_by('-date')
        self.fields['episode_atu'].queryset = EpisodeATU.objects.select_related('visite__patient').order_by('-date_heure_arrivee')
        self.fields['episode_atu'].required = False

    def clean(self):
        cleaned = super().clean()
        visite = cleaned.get('visite')
        episode_atu = cleaned.get('episode_atu')
        patient = cleaned.get('patient')
        # Cohérence patient ↔ visite
        if visite and patient and visite.patient_id != patient.pk:
            raise ValidationError("La visite ne correspond pas au patient sélectionné.")
        # Cohérence visite ↔ episode_atu
        if episode_atu and visite and episode_atu.visite_id != visite.pk:
            raise ValidationError("L'épisode ATU ne correspond pas à la visite sélectionnée.")
        return cleaned


# ╔════════════════════════════════════════════════════════════╗
# ║  DIAGNOSTIC ADMISSION                                      ║
# ╚════════════════════════════════════════════════════════════╝

class DiagnosticAdmissionForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = DiagnosticAdmission
        fields = [
            'patient', 'admission', 'hospitalisation', 'observation',
            'version', 'problem_libelle', 'type', 'libelle', 'code_cim',
            'date_diagnostic', 'id_auteur', 'statut',
        ]
        widgets = {
            'date_diagnostic': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['patient'].queryset = Patient.objects.order_by('nom', 'prenom')
        self.fields['admission'].queryset = Admission.objects.select_related('patient').order_by('-date_heure_admission')
        self.fields['hospitalisation'].queryset = Hospitalisation.objects.select_related('patient').order_by('-date_heure_entree')
        self.fields['hospitalisation'].required = False

    def clean(self):
        cleaned = super().clean()
        admission = cleaned.get('admission')
        hospitalisation = cleaned.get('hospitalisation')
        patient = cleaned.get('patient')
        # Cohérence patient ↔ admission
        if admission and patient and admission.patient_id != patient.pk:
            raise ValidationError("L'admission ne correspond pas au patient sélectionné.")
        # Cohérence admission ↔ hospitalisation
        if hospitalisation and admission and hospitalisation.admission_id != admission.pk:
            raise ValidationError("L'hospitalisation ne correspond pas à l'admission sélectionnée.")
        return cleaned


# ╔════════════════════════════════════════════════════════════╗
# ║  IMPORT / EXPORT — source de vérité                        ║
# ╚════════════════════════════════════════════════════════════╝

FK_CONFIG = {
    'DiagnosticConsultation': {
        'patient_numero': ('patient', Patient, 'numero_patient'),
        'visite_id': ('visite', Visite, 'id'),
        'episode_atu_id': ('episode_atu', EpisodeATU, 'id'),
    },
    'DiagnosticAdmission': {
        'patient_numero': ('patient', Patient, 'numero_patient'),
        'admission_id': ('admission', Admission, 'id'),
        'hospitalisation_id': ('hospitalisation', Hospitalisation, 'id'),
    },
}


COLONNES_IMPORT_EXPORT = {
    'DiagnosticConsultation': [
        ('patient__numero_patient', 'patient_numero'),
        ('visite__id', 'visite_id'),
        ('episode_atu__id', 'episode_atu_id'),
        ('problem_libelle', 'problem_libelle'),
        ('type', 'type'),
        ('libelle', 'libelle'),
        ('code_cim', 'code_cim'),
        ('date_diagnostic', 'date_diagnostic'),
        ('statut', 'statut'),
    ],
    'DiagnosticAdmission': [
        ('patient__numero_patient', 'patient_numero'),
        ('admission__id', 'admission_id'),
        ('hospitalisation__id', 'hospitalisation_id'),
        ('version', 'version'),
        ('problem_libelle', 'problem_libelle'),
        ('type', 'type'),
        ('libelle', 'libelle'),
        ('code_cim', 'code_cim'),
        ('date_diagnostic', 'date_diagnostic'),
        ('statut', 'statut'),
    ],
}


ORDRE_EXPORT = {
    'DiagnosticConsultation': ('patient__numero_patient', '-date_diagnostic'),
    'DiagnosticAdmission': ('patient__numero_patient', '-date_diagnostic'),
}


_EXEMPLES_VALEURS = {
    'patient_numero': 'PAT-2026-000001',
    'visite_id': '<uuid>',
    'episode_atu_id': '<uuid>',
    'admission_id': '<uuid>',
    'hospitalisation_id': '<uuid>',
    'problem_libelle': 'Fièvre prolongée',
    'type': 'principal',
    'libelle': 'Paludisme',
    'code_cim': 'B54',
    'date_diagnostic': '2026-03-15 10:30',
    'statut': 'confirme',
    'version': '1',
}


def exemple_ligne_pour(modele_label: str) -> list[str]:
    return [_EXEMPLES_VALEURS.get(nom, '') for _, nom in COLONNES_IMPORT_EXPORT[modele_label]]


# ╔════════════════════════════════════════════════════════════╗
# ║  IMPORT / EXPORT — formulaires                             ║
# ╚════════════════════════════════════════════════════════════╝

class ImportFileForm(BootstrapFormMixin, forms.Form):
    fichier = forms.FileField(
        label='Fichier à importer',
        help_text='Formats acceptés : JSON, CSV, XLSX.',
    )
    mode = forms.ChoiceField(
        label='Mode',
        choices=[
            ('valider', 'Valider uniquement (prévisualisation)'),
            ('executer', 'Valider et importer'),
        ],
        initial='valider',
        widget=forms.RadioSelect,
    )


class ExportForm(BootstrapFormMixin, forms.Form):
    format = forms.ChoiceField(
        label='Format',
        choices=[('csv', 'CSV'), ('xlsx', 'Excel (XLSX)')],
        initial='csv',
    )


class DiagnosticConsultationImportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = DiagnosticConsultation
        fields = [
            'patient', 'visite', 'episode_atu',
            'problem_libelle', 'type', 'libelle', 'code_cim',
            'date_diagnostic', 'statut',
        ]


class DiagnosticAdmissionImportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = DiagnosticAdmission
        fields = [
            'patient', 'admission', 'hospitalisation',
            'version', 'problem_libelle', 'type', 'libelle', 'code_cim',
            'date_diagnostic', 'statut',
        ]


