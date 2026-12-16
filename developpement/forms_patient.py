# developpement/forms_patient.py
from django import forms
from core.forms import BootstrapFormMixin
from .models import DeveloppementPsychomoteur, DeveloppementStaturoPonderal, TannerGarcon, TannerFille

class DPMPatientForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = DeveloppementPsychomoteur
        exclude = ['patient', 'cree_par']
        widgets = {
            'date_evaluation': forms.DateInput(attrs={'type': 'date'}),
            'observations': forms.Textarea(attrs={'rows': 3}),
        }

class StaturoPatientForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = DeveloppementStaturoPonderal
        exclude = ['patient', 'cree_par']
        widgets = {
            'date_mesure': forms.DateInput(attrs={'type': 'date'}),
            'observations': forms.Textarea(attrs={'rows': 2}),
        }

class TannerGarconPatientForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = TannerGarcon
        exclude = ['patient', 'cree_par']
        widgets = {
            'date_evaluation': forms.DateInput(attrs={'type': 'date'}),
            'observations': forms.Textarea(attrs={'rows': 3}),
        }

class TannerFillePatientForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = TannerFille
        exclude = ['patient', 'cree_par']
        widgets = {
            'date_evaluation': forms.DateInput(attrs={'type': 'date'}),
            'observations': forms.Textarea(attrs={'rows': 3}),
        }


