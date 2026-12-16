# social/forms_patient.py
from django import forms
from core.forms import BootstrapFormMixin
from .models import Social

class SocialPatientForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Social
        exclude = ['patient', 'cree_par']
        widgets = {'observations': forms.Textarea(attrs={'rows': 3})}

