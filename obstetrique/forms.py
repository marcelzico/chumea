from django import forms

from core.forms import BootstrapFormMixin
from patients.models import Patient
from .models import Grossesse, Accouchement
from .constants import (
    SEROLOGIE_ITEMS, SEROLOGIE_RESULTAT_CHOICES,
    LEUCORRHEE_COULEUR_CHOICES, LEUCORRHEE_ODEUR_CHOICES, LEUCORRHEE_QUANTITE_CHOICES,
)


class GrossesseForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Grossesse
        fields = [
            'patient', 'gravida', 'parite', 'avortement', 'nombre_enfant',
            'cpn_debut', 'cpn_debut_approximative', 'cpn_nombre', 'cpn_rythme', 'cpn_lieu',
            'vat_nombre',
            'serologie_faite', 'serologie_resultat',
            'echographie_nombre', 'echographie_resultat',
            'pathologie_grossesse',
            'leucorrhee_couleur', 'leucorrhee_odeur', 'leucorrhee_quantite', 'leucorrhee_traitee',
            'prise_faf', 'duree_faf_mois',
            'prise_medicament', 'prise_tabac', 'prise_alcool', 'prise_decoction',
            'note_grossesse', 'conclusion',
        ]
        widgets = {
            'cpn_debut': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'pathologie_grossesse': forms.Textarea(attrs={'rows': 2}),
            'echographie_resultat': forms.Textarea(attrs={'rows': 2}),
            'prise_medicament': forms.Textarea(attrs={'rows': 2}),
            'note_grossesse': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['patient'].queryset = Patient.objects.order_by('nom', 'prenom')


class AccouchementForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Accouchement
        fields = [
            'patient', 'lieu', 'travail_duree', 'poussee_duree',
            'la_aspect', 'la_odeur', 'la_quantite',
            'voie', 'cri', 'asphyxie', 'reanimation', 'reanimation_duree',
            'mode_accouchement', 'apgar_indice', 'terme',
            'poids_naissance', 'trophie', 'presentation', 'observations',
        ]
        widgets = {'observations': forms.Textarea(attrs={'rows': 3})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['patient'].queryset = Patient.objects.order_by('nom', 'prenom')


# ===========================================================================
# Formulaires d'import
# ===========================================================================
class GrossesseImportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Grossesse
        fields = [
            'patient', 'gravida', 'parite', 'avortement', 'nombre_enfant',
            'cpn_debut', 'cpn_debut_approximative', 'cpn_nombre', 'cpn_rythme', 'cpn_lieu',
            'vat_nombre', 'serologie_faite', 'serologie_resultat',
            'echographie_nombre', 'echographie_resultat',
            'pathologie_grossesse',
            'leucorrhee_couleur', 'leucorrhee_odeur', 'leucorrhee_quantite', 'leucorrhee_traitee',
            'prise_faf', 'duree_faf_mois',
            'prise_medicament', 'prise_tabac', 'prise_alcool', 'prise_decoction',
            'note_grossesse', 'conclusion',
        ]


class AccouchementImportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Accouchement
        fields = [
            'patient', 'lieu', 'travail_duree', 'poussee_duree',
            'la_aspect', 'la_odeur', 'la_quantite',
            'voie', 'cri', 'asphyxie', 'reanimation', 'reanimation_duree',
            'mode_accouchement', 'apgar_indice', 'terme',
            'poids_naissance', 'trophie', 'presentation', 'observations',
        ]


# ===========================================================================
# Import / Export — source de vérité
# ===========================================================================
FK_CONFIG = {
    'Grossesse': {'patient_numero': ('patient', Patient, 'numero_patient')},
    'Accouchement': {'patient_numero': ('patient', Patient, 'numero_patient')},
}

COLONNES_IMPORT_EXPORT = {
    'Grossesse': [
        ('patient__numero_patient', 'patient_numero'),
        ('gravida', 'gravida'), ('parite', 'parite'),
        ('avortement', 'avortement'), ('nombre_enfant', 'nombre_enfant'),
        ('cpn_debut', 'cpn_debut'), ('cpn_debut_approximative', 'cpn_debut_approximative'),
        ('cpn_nombre', 'cpn_nombre'), ('cpn_rythme', 'cpn_rythme'), ('cpn_lieu', 'cpn_lieu'),
        ('vat_nombre', 'vat_nombre'),
        ('serologie_faite', 'serologie_faite'), ('serologie_resultat', 'serologie_resultat'),
        ('echographie_nombre', 'echographie_nombre'), ('echographie_resultat', 'echographie_resultat'),
        ('pathologie_grossesse', 'pathologie_grossesse'),
        ('leucorrhee_couleur', 'leucorrhee_couleur'),
        ('leucorrhee_odeur', 'leucorrhee_odeur'),
        ('leucorrhee_quantite', 'leucorrhee_quantite'),
        ('leucorrhee_traitee', 'leucorrhee_traitee'),
        ('prise_faf', 'prise_faf'), ('duree_faf_mois', 'duree_faf_mois'),
        ('prise_medicament', 'prise_medicament'),
        ('prise_tabac', 'prise_tabac'), ('prise_alcool', 'prise_alcool'),
        ('prise_decoction', 'prise_decoction'),
        ('note_grossesse', 'note_grossesse'), ('conclusion', 'conclusion'),
    ],
    'Accouchement': [
        ('patient__numero_patient', 'patient_numero'),
        ('lieu', 'lieu'), ('travail_duree', 'travail_duree'), ('poussee_duree', 'poussee_duree'),
        ('la_aspect', 'la_aspect'), ('la_odeur', 'la_odeur'), ('la_quantite', 'la_quantite'),
        ('voie', 'voie'), ('cri', 'cri'), ('asphyxie', 'asphyxie'),
        ('reanimation', 'reanimation'), ('reanimation_duree', 'reanimation_duree'),
        ('mode_accouchement', 'mode_accouchement'),
        ('apgar_indice', 'apgar_indice'), ('terme', 'terme'),
        ('poids_naissance', 'poids_naissance'), ('trophie', 'trophie'),
        ('presentation', 'presentation'), ('observations', 'observations'),
    ],
}

ORDRE_EXPORT = {
    'Grossesse': ('patient__numero_patient', '-created_at'),
    'Accouchement': ('patient__numero_patient', '-created_at'),
}


_EXEMPLES_VALEURS = {
    'patient_numero': 'PAT-2026-000001',
    'gravida': '2', 'parite': '1', 'avortement': '0', 'nombre_enfant': '1',
    'cpn_debut': '2025-10-15', 'cpn_debut_approximative': 'false',
    'cpn_nombre': '4', 'cpn_rythme': 'Mensuel', 'cpn_lieu': 'CSB Ambohimiandra',
    'vat_nombre': '2',
    'serologie_faite': '{"vih":true,"vdrl":true,"hbs":false,"hcv":false,"toxo":true,"rubeole":false,"glycemie":true,"groupe_rh":true}',
    'serologie_resultat': '{"vih":"negatif","vdrl":"negatif","toxo":"positif","glycemie":"inconnu","groupe_rh":"negatif"}',
    'echographie_nombre': '2', 'echographie_resultat': 'Grossesse évolutive unique',
    'pathologie_grossesse': '',
    'leucorrhee_couleur': '', 'leucorrhee_odeur': '', 'leucorrhee_quantite': '',
    'leucorrhee_traitee': 'false',
    'prise_faf': 'true', 'duree_faf_mois': '3',
    'prise_medicament': '', 'prise_tabac': 'false', 'prise_alcool': 'false', 'prise_decoction': 'false',
    'note_grossesse': '', 'conclusion': 'en_cours',
    'lieu': 'CHU Mère-Enfant', 'travail_duree': '8h', 'poussee_duree': '30min',
    'la_aspect': 'clair', 'la_odeur': 'normale', 'la_quantite': 'normale',
    'voie': 'basse', 'cri': 'true', 'asphyxie': 'false', 'reanimation': 'false',
    'reanimation_duree': '', 'mode_accouchement': 'spontane',
    'apgar_indice': '9', 'terme': 'a_terme', 'poids_naissance': '3200',
    'trophie': 'normal', 'presentation': 'cephale', 'observations': '',
}


def exemple_ligne_pour(modele_label: str) -> list[str]:
    return [_EXEMPLES_VALEURS.get(nom, '') for _, nom in COLONNES_IMPORT_EXPORT[modele_label]]


class ImportFileForm(BootstrapFormMixin, forms.Form):
    fichier = forms.FileField(label='Fichier à importer', help_text='Formats : JSON, CSV, XLSX.')
    mode = forms.ChoiceField(
        label='Mode',
        choices=[('valider', 'Valider uniquement (prévisualisation)'), ('executer', 'Valider et importer')],
        initial='valider', widget=forms.RadioSelect,
    )


class ExportForm(BootstrapFormMixin, forms.Form):
    format = forms.ChoiceField(
        label='Format', choices=[('csv', 'CSV'), ('xlsx', 'Excel (XLSX)')], initial='csv',
    )

