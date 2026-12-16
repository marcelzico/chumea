"""
Formulaires M12 consultations.

Contient :
- VisiteForm, SuiviPostHospitalisationForm (formulaires web)
- *ImportForm (pour le moteur import/export du socle)
- FK_CONFIG / COLONNES_IMPORT_EXPORT / ORDRE_EXPORT / exemple_ligne_pour
- ImportFileForm / ExportForm
"""
from django import forms

from core.forms import BootstrapFormMixin
from patients.models import Patient
from observations.models import ObservationInstance
from parcours.models import Hospitalisation
from diagnostics.models import Diagnostic
from actes.models import Prescription

from .models import Visite, SuiviPostHospitalisation


# ===========================================================================
# Visite
# ===========================================================================
class VisiteForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Visite
        fields = [
            'patient', 'id_medecin', 'type_visite', 'date', 'heure_debut',
            'heure_fin', 'statut', 'raison', 'deroulement', 'conclusion',
            'decision', 'observation_medicale', 'diagnostic', 'prescription',
        ]
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'heure_debut': forms.TimeInput(attrs={'type': 'time'}),
            'heure_fin': forms.TimeInput(attrs={'type': 'time'}),
            'raison': forms.Textarea(attrs={'rows': 3}),
            'deroulement': forms.Textarea(attrs={'rows': 3}),
            'conclusion': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['patient'].queryset = Patient.objects.order_by('nom', 'prenom')
        self.fields['observation_medicale'].queryset = (
            ObservationInstance.objects.select_related('patient').order_by('-date_heure')
        )
        self.fields['diagnostic'].queryset = (
            Diagnostic.objects.select_related('patient').order_by('-date_diagnostic')
        )
        self.fields['prescription'].queryset = (
            Prescription.objects.select_related('patient').order_by('-date_heure')
        )


# ===========================================================================
# Suivi post-hospitalisation
# ===========================================================================
class SuiviPostHospitalisationForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = SuiviPostHospitalisation
        fields = [
            'patient', 'hospitalisation', 'date_heure', 'type_suivi', 'motif',
            'observation_medicale', 'id_professionnel', 'statut',
        ]
        widgets = {
            'date_heure': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'motif': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['patient'].queryset = Patient.objects.order_by('nom', 'prenom')
        self.fields['hospitalisation'].queryset = (
            Hospitalisation.objects.select_related('patient').order_by('-date_heure_entree')
        )
        self.fields['observation_medicale'].queryset = (
            ObservationInstance.objects.select_related('patient').order_by('-date_heure')
        )


# ===========================================================================
# Import / Export — source de vérité
# ===========================================================================
FK_CONFIG = {
    'Visite': {
        'patient_numero': ('patient', Patient, 'numero_patient'),
        'observation_ref': ('observation_medicale', ObservationInstance, 'id'),
        'diagnostic_ref': ('diagnostic', Diagnostic, 'id'),
        'prescription_ref': ('prescription', Prescription, 'id'),
        'medecin_username': ('id_medecin', None, 'username'),  # résolu via get_user_model ci-dessous
    },
    'SuiviPostHospitalisation': {
        'patient_numero': ('patient', Patient, 'numero_patient'),
        'hospitalisation_ref': ('hospitalisation', Hospitalisation, 'id'),
        'observation_ref': ('observation_medicale', ObservationInstance, 'id'),
        'professionnel_username': ('id_professionnel', None, 'username'),
    },
}
# Résolution des FK vers Utilisateur (AUTH_USER_MODEL) — remplace les None
from django.contrib.auth import get_user_model
Utilisateur = get_user_model()
FK_CONFIG['Visite']['medecin_username'] = ('id_medecin', Utilisateur, 'username')
FK_CONFIG['SuiviPostHospitalisation']['professionnel_username'] = ('id_professionnel', Utilisateur, 'username')


COLONNES_IMPORT_EXPORT = {
    'Visite': [
        ('patient__numero_patient', 'patient_numero'),
        ('id_medecin__username', 'medecin_username'),
        ('type_visite', 'type_visite'),
        ('date', 'date'),
        ('heure_debut', 'heure_debut'),
        ('heure_fin', 'heure_fin'),
        ('statut', 'statut'),
        ('raison', 'raison'),
        ('deroulement', 'deroulement'),
        ('conclusion', 'conclusion'),
        ('decision', 'decision'),
        ('observation_medicale__id', 'observation_ref'),
        ('diagnostic__id', 'diagnostic_ref'),
        ('prescription__id', 'prescription_ref'),
    ],
    'SuiviPostHospitalisation': [
        ('patient__numero_patient', 'patient_numero'),
        ('hospitalisation__id', 'hospitalisation_ref'),
        ('date_heure', 'date_heure'),
        ('type_suivi', 'type_suivi'),
        ('motif', 'motif'),
        ('observation_medicale__id', 'observation_ref'),
        ('id_professionnel__username', 'professionnel_username'),
        ('statut', 'statut'),
    ],
}

ORDRE_EXPORT = {
    'Visite': ('patient__numero_patient', '-date', 'heure_debut'),
    'SuiviPostHospitalisation': ('patient__numero_patient', '-date_heure'),
}


_EXEMPLES_VALEURS = {
    'patient_numero': 'PAT-2026-000001',
    'medecin_username': 'dr.rakoto',
    'type_visite': 'consultation_externe',
    'date': '2026-06-15',
    'heure_debut': '08:30',
    'heure_fin': '09:00',
    'statut': 'terminee',
    'raison': 'Fièvre persistante',
    'deroulement': 'Examen clinique normal',
    'conclusion': 'Paludisme simple',
    'decision': 'retour_domicile',
    'observation_ref': '',
    'diagnostic_ref': '',
    'prescription_ref': '',
    'hospitalisation_ref': '',
    'date_heure': '2026-06-20 10:00',
    'type_suivi': 'consultation',
    'motif': 'Contrôle post-hospitalisation',
    'professionnel_username': 'inf.marie',
}


def exemple_ligne_pour(modele_label: str) -> list[str]:
    return [_EXEMPLES_VALEURS.get(nom, '') for _, nom in COLONNES_IMPORT_EXPORT[modele_label]]


# ===========================================================================
# Formulaires d'import/export
# ===========================================================================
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


# ===========================================================================
# Import forms (ModelForm — toutes les FK dans Meta.fields — règle 15)
# ===========================================================================
class VisiteImportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Visite
        fields = [
            'patient', 'id_medecin', 'type_visite', 'date', 'heure_debut',
            'heure_fin', 'statut', 'raison', 'deroulement', 'conclusion',
            'decision', 'observation_medicale', 'diagnostic', 'prescription',
        ]


class SuiviPostHospitalisationImportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = SuiviPostHospitalisation
        fields = [
            'patient', 'hospitalisation', 'date_heure', 'type_suivi', 'motif',
            'observation_medicale', 'id_professionnel', 'statut',
        ]

