from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, UpdateView, DeleteView
from patients.models import Patient
from .models import Grossesse, Accouchement
from .forms_patient import GrossessePatientForm, AccouchementPatientForm
from .constants import SEROLOGIE_ITEMS

class BaseObstetriquePatientView:
    onglet = 'obstetrique'
    def dispatch(self, request, *args, **kwargs):
        self.patient = get_object_or_404(Patient, pk=kwargs.get('patient_pk'))
        return super().dispatch(request, *args, **kwargs)
    def form_valid(self, form):
        form.instance.patient = self.patient
        form.instance.cree_par = self.request.user
        return super().form_valid(form)
    def get_success_url(self):
        from django.contrib import messages
        messages.success(self.request, "Enregistrement réussi.")
        return reverse_lazy('patients_web:patient_detail', kwargs={'pk': self.patient.pk}) + '?onglet=obstetrique'

# Grossesse
class GrossessePatientCreateView(BaseObstetriquePatientView, CreateView):
    model = Grossesse
    form_class = GrossessePatientForm
    template_name = 'obstetrique/grossesse_form.html'
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = 'Nouvelle grossesse'
        ctx['patient'] = self.patient
        # Ajout des données sérologie pour le template
        ctx['serologie_items'] = SEROLOGIE_ITEMS
        return ctx

class GrossessePatientUpdateView(BaseObstetriquePatientView, UpdateView):
    model = Grossesse
    form_class = GrossessePatientForm
    template_name = 'obstetrique/grossesse_form.html'

class GrossessePatientDeleteView(BaseObstetriquePatientView, DeleteView):
    model = Grossesse
    template_name = 'obstetrique/confirm_delete.html'

# Accouchement (idem)
class AccouchementPatientCreateView(BaseObstetriquePatientView, CreateView):
    model = Accouchement
    form_class = AccouchementPatientForm
    template_name = 'obstetrique/accouchement_form.html'
    
class AccouchementPatientUpdateView(BaseObstetriquePatientView, UpdateView):
    model = Accouchement
    form_class = AccouchementPatientForm
    template_name = 'obstetrique/accouchement_form.html'

class AccouchementPatientDeleteView(BaseObstetriquePatientView, DeleteView):
    model = Accouchement
    template_name = 'obstetrique/confirm_delete.html'


