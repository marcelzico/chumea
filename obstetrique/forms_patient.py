# obstetrique/forms_patient.py
from django import forms
from core.forms import BootstrapFormMixin
from .models import Grossesse, Accouchement
from .constants import SEROLOGIE_ITEMS, SEROLOGIE_RESULTAT_CHOICES

class GrossessePatientForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Grossesse
        exclude = ['patient', 'cree_par'] # Exclus car gérés par la vue
        widgets = {
            'cpn_debut': forms.DateInput(attrs={'type': 'date'}),
            'pathologie_grossesse': forms.Textarea(attrs={'rows': 2}),
            'echographie_resultat': forms.Textarea(attrs={'rows': 2}),
            'prise_medicament': forms.Textarea(attrs={'rows': 2}),
            'note_grossesse': forms.Textarea(attrs={'rows': 3}),
        }

class AccouchementPatientForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Accouchement
        exclude = ['patient', 'cree_par']
        widgets = {'observations': forms.Textarea(attrs={'rows': 3})}

