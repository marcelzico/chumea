from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import CreateView, UpdateView, DeleteView
from patients.models import Patient
from .models import Social
from .forms_patient import SocialPatientForm

class SocialPatientBaseView:
    def dispatch(self, request, *args, **kwargs):
        self.patient = get_object_or_404(Patient, pk=kwargs.get('patient_pk'))
        return super().dispatch(request, *args, **kwargs)
    
    def form_valid(self, form):
        form.instance.patient = self.patient
        form.instance.cree_par = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        from django.contrib import messages
        messages.success(self.request, "Fiche sociale enregistrée.")
        return reverse_lazy('patients_web:patient_detail', kwargs={'pk': self.patient.pk}) + '?onglet=social'

class SocialPatientCreateView(SocialPatientBaseView, CreateView):
    model = Social
    form_class = SocialPatientForm
    template_name = 'social/formulaire.html'

class SocialPatientUpdateView(SocialPatientBaseView, UpdateView):
    model = Social
    form_class = SocialPatientForm
    template_name = 'social/formulaire.html'


