from django import forms

from core.forms import BootstrapFormMixin
from patients.models import Patient
from .models import Allaitement, Alimentation, VaccinationPev, VaccinationHorsPev


# ===========================================================================
# Formulaires dédiés « depuis fiche patient » (patient fixé par l'URL)
# — PAS de champ 'patient' : il est injecté par la vue
# ===========================================================================
class AllaitementPatientForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Allaitement
        fields = [
            'type_allaitement',
            'age_allaitement_maternel_exclusif', 'frequence_allaitement',
            'age_diversification', 'aliment_diversification',
            'age_sevrage', 'remarque',
        ]
        widgets = {
            'aliment_diversification': forms.Textarea(attrs={'rows': 2}),
            'remarque': forms.Textarea(attrs={'rows': 2}),
        }


class AlimentationPatientForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Alimentation
        fields = [
            'type_alimentation', 'aliments', 'description',
            'frequence', 'appetit', 'conclusion',
        ]
        widgets = {
            'aliments': forms.Textarea(attrs={'rows': 2}),
            'description': forms.Textarea(attrs={'rows': 2}),
        }


class VaccinationPevPatientForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = VaccinationPev
        fields = [
            'carnet_ref', 'multiple_lieu', 'lieu',
            'bcg', 'date_bcg', 'vpo_0', 'date_vpo_0',
            'sem_6', 'date_sem_6', 'sem_10', 'date_sem_10',
            'sem_14', 'date_sem_14',
            'mois_9', 'date_mois_9', 'mois_15', 'date_mois_15',
            'remarque', 'conclusion',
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


class VaccinationHorsPevPatientForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = VaccinationHorsPev
        fields = [
            'reference', 'lieu', 'date', 'vaccin',
            'dose_recu', 'dose_total_prevu', 'indication', 'remarque',
        ]
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'indication': forms.Textarea(attrs={'rows': 2}),
            'remarque': forms.Textarea(attrs={'rows': 2}),
        }


# ===========================================================================
# Formulaires d'import (avec patient, pour le moteur d'import/export)
# ===========================================================================
class AllaitementImportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Allaitement
        fields = [
            'patient', 'type_allaitement',
            'age_allaitement_maternel_exclusif', 'frequence_allaitement',
            'age_diversification', 'aliment_diversification',
            'age_sevrage', 'remarque',
        ]


class AlimentationImportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Alimentation
        fields = [
            'patient', 'type_alimentation', 'aliments',
            'description', 'frequence', 'appetit', 'conclusion',
        ]


class VaccinationPevImportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = VaccinationPev
        fields = [
            'patient', 'carnet_ref', 'multiple_lieu', 'lieu',
            'bcg', 'date_bcg', 'vpo_0', 'date_vpo_0',
            'sem_6', 'date_sem_6', 'sem_10', 'date_sem_10',
            'sem_14', 'date_sem_14',
            'mois_9', 'date_mois_9', 'mois_15', 'date_mois_15',
            'remarque', 'conclusion',
        ]


class VaccinationHorsPevImportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = VaccinationHorsPev
        fields = [
            'patient', 'reference', 'lieu', 'date', 'vaccin',
            'dose_recu', 'dose_total_prevu', 'indication', 'remarque',
        ]

