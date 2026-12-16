from django import forms
from django.core.exceptions import ValidationError

from core.forms import BootstrapFormMixin, make_inline_formset
from .models import (
    AntecedentMedical, AntecedentChirurgical,
    AntecedentFamilial, MaladieChronique, Allergie,
)
from .constants import TARES_FAMILIALES_CHOICES


class _TaresWidget(forms.CheckboxSelectMultiple):
    """Widget multi-checkbox stylé pour le champ JSON tares_familiales."""

    def __init__(self, attrs=None, choices=()):
        base = {
            'class': 'form-check-input',
        }
        if attrs:
            base.update(attrs)
        super().__init__(base, choices)

    def id_for_label(self, id_, index=None):
        return None


class TaresFamilialesField(forms.MultipleChoiceField):
    """
    Champ MultipleChoiceField dédié aux tares familiales.
    Rend une grille Bootstrap de checkboxes, chacune avec son label.
    """

    widget = _TaresWidget

    def __init__(self, *args, **kwargs):
        kwargs.setdefault('choices', TARES_FAMILIALES_CHOICES)
        kwargs.setdefault('required', False)
        super().__init__(*args, **kwargs)


class AntecedentMedicalForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = AntecedentMedical
        fields = [
            'patient', 'contexte', 'date_periode', 'date_approximatif',
            'duree', 'traitement_recu',
        ]
        widgets = {
            'date_periode': forms.DateInput(attrs={'type': 'date'}),
            'contexte': forms.Textarea(attrs={'rows': 3}),
            'traitement_recu': forms.Textarea(attrs={'rows': 3}),
        }
        labels = {
            'date_approximatif': 'La date ci-dessus est approximative',
            'duree': 'Durée / chronicité',
        }


class AntecedentChirurgicalForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = AntecedentChirurgical
        fields = [
            'patient', 'contexte', 'indication', 'date_periode',
            'date_approximatif', 'duree', 'complications',
        ]
        widgets = {
            'date_periode': forms.DateInput(attrs={'type': 'date'}),
            'contexte': forms.Textarea(attrs={'rows': 3}),
            'indication': forms.Textarea(attrs={'rows': 2}),
            'complications': forms.Textarea(attrs={'rows': 3}),
        }
        labels = {
            'date_approximatif': 'La date ci-dessus est approximative',
            'duree': "Durée de l'intervention / convalescence",
        }


class AntecedentFamilialForm(BootstrapFormMixin, forms.ModelForm):
    tares_familiales = TaresFamilialesField(label='Tares familiales')

    class Meta:
        model = AntecedentFamilial
        fields = [
            'patient', 'rang_fratrie',
            'etat_sante_ascendant_maternel',
            'etat_sante_ascendant_paternel',
            'etat_sante_collateraux',
            'tares_familiales',
        ]
        widgets = {
            'etat_sante_ascendant_maternel': forms.Textarea(attrs={'rows': 2}),
            'etat_sante_ascendant_paternel': forms.Textarea(attrs={'rows': 2}),
            'etat_sante_collateraux': forms.Textarea(attrs={'rows': 2}),
            'rang_fratrie': forms.TextInput(attrs={'placeholder': 'ex. 2e, jumelle, aîné…'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk and isinstance(self.instance.tares_familiales, list):
            self.initial['tares_familiales'] = self.instance.tares_familiales

    def clean_tares_familiales(self):
        return list(self.cleaned_data.get('tares_familiales') or [])


class MaladieChroniqueForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = MaladieChronique
        fields = [
            'patient', 'pathologie', 'traitement', 'medecin_traitant',
            'connu_depuis', 'observations', 'cree_par', 
        ]
        widgets = {
            'connu_depuis': forms.DateInput(attrs={'type': 'date'}),
            'traitement': forms.Textarea(attrs={'rows': 2}),
            'observations': forms.Textarea(attrs={'rows': 2}),
        }


class AllergieForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Allergie
        fields = [
            'patient', 'allergene', 'classification', 'type_reaction',
            'manifestations', 'gravite', 'date_decouverte', 'statut', 'observations',
        ]
        widgets = {
            'date_decouverte': forms.DateInput(attrs={'type': 'date'}),
            'manifestations': forms.Textarea(attrs={'rows': 2}),
            'observations': forms.Textarea(attrs={'rows': 2}),
        }

    def clean(self):
        cleaned = super().clean()
        statut = cleaned.get('statut')
        allergene = (cleaned.get('allergene') or '').strip()
        patient = cleaned.get('patient')
        if statut == 'actif' and patient and allergene:
            qs = Allergie.all_objects.filter(
                patient=patient, allergene__iexact=allergene, statut='actif',
            )
            if self.instance and self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise ValidationError(
                    "Une allergie active existe déjà pour ce patient avec cet allergène."
                )
        return cleaned


# Inlines (facultatif — utile si on veut un formset dans un formulaire Patient custom)
AntecedentMedicalInlineFormSet = make_inline_formset(
    parent_model=__import__('patients.models', fromlist=['Patient']).Patient,
    child_model=AntecedentMedical,
    child_fields=['contexte', 'date_periode', 'duree', 'traitement_recu'],
    extra=1,
)


