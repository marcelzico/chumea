import json
from pathlib import Path

from django import forms

from core.forms import BootstrapFormMixin
from patients.models import Patient
from .models import (
    DeveloppementPsychomoteur, DeveloppementStaturoPonderal,
    TannerGarcon, TannerFille,
)


# ---------------------------------------------------------------------------
# Chargement de la grille DPM (une fois au chargement du module)
# ---------------------------------------------------------------------------
_GRILLE_PATH = Path(__file__).resolve().parent / 'data' / 'grille_dpm_oms.json'
try:
    with open(_GRILLE_PATH, encoding='utf-8') as _f:
        GRILLE_DPM = json.load(_f)
except (FileNotFoundError, json.JSONDecodeError):
    GRILLE_DPM = {'langage': {}, 'motricite': {}, 'prehension': {}, 'relationnel': {}}


# ===========================================================================
# Formulaires
# ===========================================================================
class DeveloppementPsychomoteurForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = DeveloppementPsychomoteur
        fields = ['patient', 'date_evaluation', 'conclusion', 'observations']
        widgets = {
            'date_evaluation': forms.DateInput(attrs={'type': 'date'}),
            'observations': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['patient'].queryset = Patient.objects.order_by('nom', 'prenom')


class DeveloppementStaturoPonderalForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = DeveloppementStaturoPonderal
        fields = [
            'patient', 'date_mesure',
            'perimetre_cranien', 'perimetre_thoracique', 'perimetre_brachial',
            'taille', 'poids', 'observations',
        ]
        widgets = {
            'date_mesure': forms.DateInput(attrs={'type': 'date'}),
            'observations': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['patient'].queryset = Patient.objects.order_by('nom', 'prenom')


class TannerGarconForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = TannerGarcon
        fields = ['patient', 'date_evaluation', 'observations']
        widgets = {
            'date_evaluation': forms.DateInput(attrs={'type': 'date'}),
            'observations': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['patient'].queryset = Patient.objects.order_by('nom', 'prenom')


class TannerFilleForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = TannerFille
        fields = ['patient', 'date_evaluation', 'observations']
        widgets = {
            'date_evaluation': forms.DateInput(attrs={'type': 'date'}),
            'observations': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['patient'].queryset = Patient.objects.order_by('nom', 'prenom')


# ===========================================================================
# Formulaires d'import
# ===========================================================================
class DeveloppementPsychomoteurImportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = DeveloppementPsychomoteur
        fields = ['patient', 'date_evaluation', 'conclusion', 'observations']


class DeveloppementStaturoPonderalImportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = DeveloppementStaturoPonderal
        fields = [
            'patient', 'date_mesure',
            'perimetre_cranien', 'perimetre_thoracique', 'perimetre_brachial',
            'taille', 'poids', 'observations',
        ]


class TannerGarconImportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = TannerGarcon
        fields = ['patient', 'date_evaluation', 'observations']


class TannerFilleImportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = TannerFille
        fields = ['patient', 'date_evaluation', 'observations']


# ===========================================================================
# Import / Export
# ===========================================================================
FK_CONFIG = {
    'DeveloppementPsychomoteur': {'patient_numero': ('patient', Patient, 'numero_patient')},
    'DeveloppementStaturoPonderal': {'patient_numero': ('patient', Patient, 'numero_patient')},
    'TannerGarcon': {'patient_numero': ('patient', Patient, 'numero_patient')},
    'TannerFille': {'patient_numero': ('patient', Patient, 'numero_patient')},
}

COLONNES_IMPORT_EXPORT = {
    'DeveloppementPsychomoteur': [
        ('patient__numero_patient', 'patient_numero'),
        ('date_evaluation', 'date_evaluation'),
        ('conclusion', 'conclusion'),
        ('observations', 'observations'),
    ],
    'DeveloppementStaturoPonderal': [
        ('patient__numero_patient', 'patient_numero'),
        ('date_mesure', 'date_mesure'),
        ('perimetre_cranien', 'perimetre_cranien'),
        ('perimetre_thoracique', 'perimetre_thoracique'),
        ('perimetre_brachial', 'perimetre_brachial'),
        ('taille', 'taille'),
        ('poids', 'poids'),
        ('observations', 'observations'),
    ],
    'TannerGarcon': [
        ('patient__numero_patient', 'patient_numero'),
        ('date_evaluation', 'date_evaluation'),
        ('observations', 'observations'),
    ],
    'TannerFille': [
        ('patient__numero_patient', 'patient_numero'),
        ('date_evaluation', 'date_evaluation'),
        ('observations', 'observations'),
    ],
}

ORDRE_EXPORT = {
    'DeveloppementPsychomoteur': ('patient__numero_patient', '-date_evaluation'),
    'DeveloppementStaturoPonderal': ('patient__numero_patient', '-date_mesure'),
    'TannerGarcon': ('patient__numero_patient', '-date_evaluation'),
    'TannerFille': ('patient__numero_patient', '-date_evaluation'),
}


_EXEMPLES_VALEURS = {
    'patient_numero': 'PAT-2026-000001',
    'date_evaluation': '2025-11-20',
    'date_mesure': '2025-11-20',
    'conclusion': 'normal',
    'observations': '',
    'perimetre_cranien': '48.5',
    'perimetre_thoracique': '52.0',
    'perimetre_brachial': '15.5',
    'taille': '95.0',
    'poids': '14.5',
}


def exemple_ligne_pour(modele_label: str) -> list[str]:
    return [_EXEMPLES_VALEURS.get(nom, '') for _, nom in COLONNES_IMPORT_EXPORT[modele_label]]


class ImportFileForm(BootstrapFormMixin, forms.Form):
    fichier = forms.FileField(label='Fichier à importer')
    mode = forms.ChoiceField(
        choices=[('valider', 'Valider (prévisualisation)'), ('executer', 'Valider et importer')],
        initial='valider', widget=forms.RadioSelect,
    )


class ExportForm(BootstrapFormMixin, forms.Form):
    format = forms.ChoiceField(choices=[('csv', 'CSV'), ('xlsx', 'XLSX')], initial='csv')
    

