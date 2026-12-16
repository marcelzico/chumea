from django.shortcuts import render

# Create your views here.
# À mettre dans chaque views_patient.py (ou dans core/views.py si tu veux factoriser)

from django.contrib import messages
from django.shortcuts import redirect, get_object_or_404
from django.urls import reverse
from django.views.generic import CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from patients.models import Patient


class PatientContextMixin(LoginRequiredMixin):
    """Mixin pour les vues cliniques : récupère le patient depuis l'URL."""
    def dispatch(self, request, *args, **kwargs):
        self.patient = get_object_or_404(Patient, pk=kwargs.get('patient_pk'))
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['patient'] = self.patient
        ctx['url_retour'] = reverse('patients_web:patient_detail', kwargs={'pk': self.patient.pk}) + '?onglet=' + self.onglet
        # Titre adapté
        ctx['titre'] = f"{self.action_label} — {self.patient.nom_complet}"
        return ctx

    def get_success_url(self):
        messages.success(self.request, self.success_message)
        # On retourne sur la fiche patient, onglet correspondant
        return reverse('patients_web:patient_detail', kwargs={'pk': self.patient.pk}) + f'?onglet={self.onglet}'