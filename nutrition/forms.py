from django import forms

from core.forms import BootstrapFormMixin
from patients.models import Patient
from .models import Allaitement, Alimentation, VaccinationPev, VaccinationHorsPev


# ===========================================================================
# Allaitement
# ===========================================================================
class AllaitementForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Allaitement
        fields = [
            'patient', 'type_allaitement',
            'age_allaitement_maternel_exclusif', 'frequence_allaitement',
            'age_diversification', 'aliment_diversification',
            'age_sevrage', 'remarque', 'cree_par',
        ]
        widgets = {
            'aliment_diversification': forms.Textarea(attrs={'rows': 2}),
            'remarque': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['patient'].queryset = Patient.objects.order_by('nom', 'prenom')


class AllaitementImportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Allaitement
        fields = [
            'patient', 'type_allaitement',
            'age_allaitement_maternel_exclusif', 'frequence_allaitement',
            'age_diversification', 'aliment_diversification',
            'age_sevrage', 'remarque', 'cree_par',
        ]


# ===========================================================================
# Alimentation
# ===========================================================================
class AlimentationForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Alimentation
        fields = [
            'patient', 'type_alimentation', 'aliments',
            'description', 'frequence', 'appetit', 'conclusion', 'cree_par',
        ]
        widgets = {
            'aliments': forms.Textarea(attrs={'rows': 2}),
            'description': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['patient'].queryset = Patient.objects.order_by('nom', 'prenom')


class AlimentationImportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Alimentation
        fields = [
            'patient', 'type_alimentation', 'aliments',
            'description', 'frequence', 'appetit', 'conclusion', 'cree_par',
        ]


# ===========================================================================
# VaccinationPev
# ===========================================================================
class VaccinationPevForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = VaccinationPev
        fields = [
            'patient', 'carnet_ref', 'multiple_lieu', 'lieu',
            'bcg', 'date_bcg', 'vpo_0', 'date_vpo_0',
            'sem_6', 'date_sem_6', 'sem_10', 'date_sem_10',
            'sem_14', 'date_sem_14',
            'mois_9', 'date_mois_9', 'mois_15', 'date_mois_15',
            'remarque',  'cree_par', 'conclusion',
        ]
        widgets = {
            'date_bcg': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'date_vpo_0': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'date_sem_6': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'date_sem_10': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'date_sem_14': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'date_mois_9': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'date_mois_15': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'lieu': forms.Textarea(attrs={'rows': 2}),
            'remarque': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['patient'].queryset = Patient.objects.order_by('nom', 'prenom')


class VaccinationPevImportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = VaccinationPev
        fields = [
            'patient', 'carnet_ref', 'multiple_lieu', 'lieu',
            'bcg', 'date_bcg', 'vpo_0', 'date_vpo_0',
            'sem_6', 'date_sem_6', 'sem_10', 'date_sem_10',
            'sem_14', 'date_sem_14',
            'mois_9', 'date_mois_9', 'mois_15', 'date_mois_15',
            'remarque',  'cree_par','conclusion',
        ]


# ===========================================================================
# VaccinationHorsPev
# ===========================================================================
class VaccinationHorsPevForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = VaccinationHorsPev
        fields = [
            'patient', 'reference', 'lieu', 'date', 'vaccin',
            'dose_recu', 'dose_total_prevu', 'indication', 'remarque', 'cree_par',
        ]
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'indication': forms.Textarea(attrs={'rows': 2}),
            'remarque': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['patient'].queryset = Patient.objects.order_by('nom', 'prenom')


class VaccinationHorsPevImportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = VaccinationHorsPev
        fields = [
            'patient', 'reference', 'lieu', 'date', 'vaccin',
            'dose_recu', 'dose_total_prevu', 'indication', 'remarque', 'cree_par',
        ]


# ===========================================================================
# Import / Export — source de vérité
# ===========================================================================
FK_CONFIG = {
    'Allaitement': {
        'patient_numero': ('patient', Patient, 'numero_patient'),
    },
    'Alimentation': {
        'patient_numero': ('patient', Patient, 'numero_patient'),
    },
    'VaccinationPev': {
        'patient_numero': ('patient', Patient, 'numero_patient'),
    },
    'VaccinationHorsPev': {
        'patient_numero': ('patient', Patient, 'numero_patient'),
    },
}

COLONNES_IMPORT_EXPORT = {
    'Allaitement': [
        ('patient__numero_patient', 'patient_numero'),
        ('type_allaitement', 'type_allaitement'),
        ('age_allaitement_maternel_exclusif', 'age_allaitement_maternel_exclusif'),
        ('frequence_allaitement', 'frequence_allaitement'),
        ('age_diversification', 'age_diversification'),
        ('aliment_diversification', 'aliment_diversification'),
        ('age_sevrage', 'age_sevrage'),
        ('remarque', 'remarque'),
    ],
    'Alimentation': [
        ('patient__numero_patient', 'patient_numero'),
        ('type_alimentation', 'type_alimentation'),
        ('aliments', 'aliments'),
        ('description', 'description'),
        ('frequence', 'frequence'),
        ('appetit', 'appetit'),
        ('conclusion', 'conclusion'),
    ],
    'VaccinationPev': [
        ('patient__numero_patient', 'patient_numero'),
        ('carnet_ref', 'carnet_ref'),
        ('multiple_lieu', 'multiple_lieu'),
        ('lieu', 'lieu'),
        ('bcg', 'bcg'), ('date_bcg', 'date_bcg'),
        ('vpo_0', 'vpo_0'), ('date_vpo_0', 'date_vpo_0'),
        ('sem_6', 'sem_6'), ('date_sem_6', 'date_sem_6'),
        ('sem_10', 'sem_10'), ('date_sem_10', 'date_sem_10'),
        ('sem_14', 'sem_14'), ('date_sem_14', 'date_sem_14'),
        ('mois_9', 'mois_9'), ('date_mois_9', 'date_mois_9'),
        ('mois_15', 'mois_15'), ('date_mois_15', 'date_mois_15'),
        ('remarque', 'remarque'),
        ('conclusion', 'conclusion'),
    ],
    'VaccinationHorsPev': [
        ('patient__numero_patient', 'patient_numero'),
        ('reference', 'reference'),
        ('lieu', 'lieu'),
        ('date', 'date'),
        ('vaccin', 'vaccin'),
        ('dose_recu', 'dose_recu'),
        ('dose_total_prevu', 'dose_total_prevu'),
        ('indication', 'indication'),
        ('remarque', 'remarque'),
    ],
}

ORDRE_EXPORT = {
    'Allaitement': ('patient__numero_patient',),
    'Alimentation': ('patient__numero_patient', '-created_at'),
    'VaccinationPev': ('patient__numero_patient',),
    'VaccinationHorsPev': ('patient__numero_patient', '-date'),
}

_EXEMPLES_VALEURS = {
    'patient_numero': 'PAT-2026-000001',
    'type_allaitement': 'maternel_exclusif',
    'age_allaitement_maternel_exclusif': '6',
    'frequence_allaitement': '5_6',
    'age_diversification': '6',
    'aliment_diversification': 'Bouillie, purée de légumes',
    'age_sevrage': '24',
    'remarque': '',
    'type_alimentation': 'Diversifiée',
    'aliments': 'Riz, légumes, viande hachée',
    'description': 'Bon appétit général',
    'frequence': '3_4',
    'appetit': 'normal',
    'conclusion': 'normocalorique',
    'carnet_ref': 'CARNET-2026-001',
    'multiple_lieu': 'false',
    'lieu': 'CHU Mère-Enfant Ambohomiandra',
    'bcg': 'true', 'date_bcg': '2026-01-15',
    'vpo_0': 'true', 'date_vpo_0': '2026-01-15',
    'sem_6': 'true', 'date_sem_6': '2026-02-15',
    'sem_10': 'false', 'date_sem_10': '',
    'sem_14': 'false', 'date_sem_14': '',
    'mois_9': 'false', 'date_mois_9': '',
    'mois_15': 'false', 'date_mois_15': '',
    'reference': 'REF-001',
    'date': '2026-03-01',
    'vaccin': 'Vaccin hors PEV',
    'dose_recu': '1',
    'dose_total_prevu': '2',
    'indication': 'Indication médicale',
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

