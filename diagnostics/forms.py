"""
Formulaires M11 — diagnostics.
"""
from django import forms

from core.forms import BootstrapFormMixin
from patients.models import Patient

from .models import Diagnostic


class DiagnosticForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Diagnostic
        fields = [
            'patient', 'observation', 'problem_libelle',
            'type', 'libelle', 'code_cim',
            'date_diagnostic', 'id_auteur', 'statut',
        ]
        widgets = {
            'date_diagnostic': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['patient'].queryset = Patient.objects.order_by('nom', 'prenom')


# ╔════════════════════════════════════════════════════════════╗
# ║  IMPORT / EXPORT — source de vérité                        ║
# ╚════════════════════════════════════════════════════════════╝

FK_CONFIG = {
    'Diagnostic': {
        'patient_numero': ('patient', Patient, 'numero_patient'),
    },
}

COLONNES_IMPORT_EXPORT = {
    'Diagnostic': [
        ('patient__numero_patient', 'patient_numero'),
        ('problem_libelle', 'problem_libelle'),
        ('type', 'type'),
        ('libelle', 'libelle'),
        ('code_cim', 'code_cim'),
        ('date_diagnostic', 'date_diagnostic'),
        ('statut', 'statut'),
    ],
}

ORDRE_EXPORT = {
    'Diagnostic': ('patient__numero_patient', '-date_diagnostic'),
}

_EXEMPLES_VALEURS = {
    'patient_numero': 'PAT-2026-000001',
    'problem_libelle': 'Fièvre prolongée',
    'type': 'principal',
    'libelle': 'Paludisme',
    'code_cim': 'B54',
    'date_diagnostic': '2026-03-15 10:30',
    'statut': 'confirme',
}


def exemple_ligne_pour(modele_label: str) -> list[str]:
    return [_EXEMPLES_VALEURS.get(nom, '') for _, nom in COLONNES_IMPORT_EXPORT[modele_label]]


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


class DiagnosticImportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Diagnostic
        fields = [
            'patient', 'observation', 'problem_libelle',
            'type', 'libelle', 'code_cim',
            'date_diagnostic', 'id_auteur', 'statut',
        ]