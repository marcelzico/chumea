"""
Formulaires M12 — consultations (contexte global).
"""
from django import forms
from django.core.exceptions import ValidationError

from core.forms import BootstrapFormMixin
from patients.models import Patient
from parcours.models import Hospitalisation

from .models import SuiviPostHospitalisation, Visite


# ╔════════════════════════════════════════════════════════════╗
# ║  VISITE                                                    ║
# ╚════════════════════════════════════════════════════════════╝

class VisiteForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Visite
        fields = [
            'patient', 'id_medecin', 'type_visite',
            'date', 'heure_debut', 'heure_fin', 'statut',
            'raison', 'deroulement', 'conclusion', 'decision',
            'fichier',
        ]
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'heure_debut': forms.TimeInput(attrs={'type': 'time'}),
            'heure_fin': forms.TimeInput(attrs={'type': 'time'}),
            'raison': forms.Textarea(attrs={'rows': 2}),
            'deroulement': forms.Textarea(attrs={'rows': 3}),
            'conclusion': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['patient'].queryset = Patient.objects.order_by('nom', 'prenom')


# ╔════════════════════════════════════════════════════════════╗
# ║  SUIVI POST-HOSPITALISATION                                ║
# ╚════════════════════════════════════════════════════════════╝

class SuiviPostHospitalisationForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = SuiviPostHospitalisation
        fields = [
            'patient', 'hospitalisation', 'date_heure',
            'type_suivi', 'motif', 'observation_medicale',
            'id_professionnel', 'statut', 'fichier',
        ]
        widgets = {
            'date_heure': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'motif': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['patient'].queryset = Patient.objects.order_by('nom', 'prenom')
        self.fields['hospitalisation'].queryset = Hospitalisation.objects.select_related('patient').order_by('-date_heure_entree')
        self.fields['hospitalisation'].required = False
        self.fields['observation_medicale'].required = False

    def clean(self):
        cleaned = super().clean()
        if not cleaned.get('hospitalisation') and not cleaned.get('observation_medicale'):
            raise ValidationError(
                "Renseigner au moins une hospitalisation ou une observation médicale."
            )
        return cleaned


# ╔════════════════════════════════════════════════════════════╗
# ║  IMPORT / EXPORT — source de vérité                        ║
# ╚════════════════════════════════════════════════════════════╝

FK_CONFIG = {
    'Visite': {
        'patient_numero': ('patient', Patient, 'numero_patient'),
    },
    'SuiviPostHospitalisation': {
        'patient_numero': ('patient', Patient, 'numero_patient'),
        'hospitalisation_id': ('hospitalisation', Hospitalisation, 'id'),
    },
}


COLONNES_IMPORT_EXPORT = {
    'Visite': [
        ('patient__numero_patient', 'patient_numero'),
        ('date', 'date'),
        ('heure_debut', 'heure_debut'),
        ('heure_fin', 'heure_fin'),
        ('type_visite', 'type_visite'),
        ('statut', 'statut'),
        ('raison', 'raison'),
        ('deroulement', 'deroulement'),
        ('conclusion', 'conclusion'),
        ('decision', 'decision'),
    ],
    'SuiviPostHospitalisation': [
        ('patient__numero_patient', 'patient_numero'),
        ('hospitalisation__id', 'hospitalisation_id'),
        ('date_heure', 'date_heure'),
        ('type_suivi', 'type_suivi'),
        ('motif', 'motif'),
        ('statut', 'statut'),
    ],
}


ORDRE_EXPORT = {
    'Visite': ('patient__numero_patient', '-date'),
    'SuiviPostHospitalisation': ('patient__numero_patient', '-date_heure'),
}


_EXEMPLES_VALEURS = {
    'patient_numero': 'PAT-2026-000001',
    'hospitalisation_id': '<uuid>',
    'date': '2026-03-15',
    'heure_debut': '09:00',
    'heure_fin': '09:30',
    'date_heure': '2026-03-15 10:00',
    'type_visite': 'consultation_externe',
    'type_suivi': 'consultation',
    'statut': 'en_cours',
    'raison': 'Fièvre',
    'deroulement': '',
    'conclusion': '',
    'decision': 'retour_domicile',
    'motif': 'Contrôle post-hospitalisation',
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


class VisiteImportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Visite
        fields = [
            'patient', 'date', 'heure_debut', 'heure_fin',
            'type_visite', 'statut', 'raison', 'deroulement',
            'conclusion', 'decision',
        ]


class SuiviPostHospitalisationImportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = SuiviPostHospitalisation
        fields = [
            'patient', 'hospitalisation', 'date_heure',
            'type_suivi', 'motif', 'observation_medicale',
            'statut',
        ]


