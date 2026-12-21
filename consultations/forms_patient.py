"""
Formulaires M12 — consultations (contexte patient).
"""
from django import forms
from django.core.exceptions import ValidationError

from core.forms import BootstrapFormMixin
from parcours.models import Hospitalisation

from .models import SuiviPostHospitalisation, Visite


class VisiteFormPatient(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Visite
        fields = [
            'id_medecin', 'type_visite',
            'date', 'heure_debut', 'heure_fin', 'statut',
            'raison', 'deroulement', 'conclusion', 'decision',
            'fichier',
        ]
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'heure_debut': forms.TimeInput(attrs={'type': 'time'}),
            'heure_fin': forms.TimeInput(attrs={'type': 'time'}),
            'raison': forms.Textarea(attrs={'rows': 2}),
            'deroulement': forms.Textarea(attrs={'rows': 3}),
            'conclusion': forms.Textarea(attrs={'rows': 3}),
        }


class SuiviPostHospitalisationFormPatient(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = SuiviPostHospitalisation
        fields = [
            'hospitalisation', 'date_heure',
            'type_suivi', 'motif', 'observation_medicale',
            'id_professionnel', 'statut', 'fichier',
        ]
        widgets = {
            'date_heure': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'motif': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, patient=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.patient = patient
        if patient:
            self.fields['hospitalisation'].queryset = Hospitalisation.objects.filter(
                patient=patient
            ).order_by('-date_heure_entree')
        else:
            self.fields['hospitalisation'].queryset = Hospitalisation.objects.none()
        self.fields['hospitalisation'].required = False
        self.fields['observation_medicale'].required = False

    def clean(self):
        cleaned = super().clean()
        if not cleaned.get('hospitalisation') and not cleaned.get('observation_medicale'):
            raise ValidationError(
                "Renseigner au moins une hospitalisation ou une observation médicale."
            )
        return cleaned


