"""
Vues web M12 — consultations (contexte patient).

URLs : /patients/<patient_pk>/consultations/...
"""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.generic import CreateView, DeleteView, DetailView, UpdateView

from patients.models import Patient

from .forms_patient import (
    SuiviPostHospitalisationFormPatient, VisiteFormPatient,
)
from .models import SuiviPostHospitalisation, Visite


def _get_patient(patient_pk):
    return get_object_or_404(Patient, pk=patient_pk)


def _get_patient_objet(model, patient_pk, pk):
    patient = _get_patient(patient_pk)
    objet = get_object_or_404(model, pk=pk, patient=patient)
    return patient, objet


def _ctx_patient_base(patient, *, titre, page_courante=None):
    return {
        'patient': patient,
        'titre': titre,
        'page_courante': page_courante,
        'url_retour': reverse('patients_web:patient_detail', args=[patient.pk]),
        'url_patient_detail': reverse('patients_web:patient_detail', args=[patient.pk]),
    }


# ╔════════════════════════════════════════════════════════════╗
# ║  PAGE PRINCIPALE — Consultations du patient                 ║
# ╚════════════════════════════════════════════════════════════╝

@login_required
def patient_consultations(request, patient_pk):
    patient = _get_patient(patient_pk)
    visites = Visite.objects.filter(patient=patient).order_by('-date', '-heure_debut')
    suivis = SuiviPostHospitalisation.objects.filter(patient=patient).order_by('-date_heure')

    return render(request, 'consultations/patient/parcours.html', {
        **_ctx_patient_base(
            patient,
            titre=f"Consultations — {patient.nom_complet}",
            page_courante='Consultations',
        ),
        'visites': visites,
        'suivis': suivis,
    })


# ╔════════════════════════════════════════════════════════════╗
# ║  VISITE — CRUD patient                                     ║
# ╚════════════════════════════════════════════════════════════╝

class VisiteCreateViewPatient(LoginRequiredMixin, CreateView):
    model = Visite
    form_class = VisiteFormPatient
    template_name = 'consultations/patient/visite_form.html'

    def get_patient(self):
        return _get_patient(self.kwargs['patient_pk'])

    def form_valid(self, form):
        form.instance.patient = self.get_patient()
        return super().form_valid(form)

    def get_success_url(self):
        messages.success(self.request, 'Visite créée.')
        return reverse('consultations_patient:visite_detail',
                       kwargs={'patient_pk': self.kwargs['patient_pk'], 'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        patient = self.get_patient()
        ctx.update(_ctx_patient_base(
            patient,
            titre=f"Nouvelle visite — {patient.nom_complet}",
            page_courante='Nouvelle visite',
        ))
        return ctx


class VisiteUpdateViewPatient(LoginRequiredMixin, UpdateView):
    model = Visite
    form_class = VisiteFormPatient
    template_name = 'consultations/patient/visite_form.html'

    def get_patient(self):
        return _get_patient(self.kwargs['patient_pk'])

    def get_object(self, queryset=None):
        _, obj = _get_patient_objet(Visite, self.kwargs['patient_pk'], self.kwargs['pk'])
        return obj

    def get_success_url(self):
        messages.success(self.request, 'Visite modifiée.')
        return reverse('consultations_patient:visite_detail',
                       kwargs={'patient_pk': self.kwargs['patient_pk'], 'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        patient = self.get_patient()
        ctx.update(_ctx_patient_base(
            patient,
            titre=f"Modifier — {self.object}",
            page_courante=str(self.object),
        ))
        return ctx


class VisiteDetailViewPatient(LoginRequiredMixin, DetailView):
    model = Visite
    template_name = 'consultations/patient/visite_detail.html'

    def get_object(self, queryset=None):
        _, obj = _get_patient_objet(Visite, self.kwargs['patient_pk'], self.kwargs['pk'])
        return obj

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        patient = _get_patient(self.kwargs['patient_pk'])
        ctx.update(_ctx_patient_base(
            patient,
            titre=str(self.object),
            page_courante=str(self.object),
        ))
        ctx['url_update'] = 'consultations_patient:visite_update'
        ctx['url_clore'] = 'consultations_patient:visite_clore'
        ctx['peut_clore'] = self.object.statut == 'en_cours'
        # ctx['admissions'] = self.object.admissions.order_by('-date_heure_admission')
        ctx['episodes_atu'] = self.object.episodes_atu.order_by('-date_heure_arrivee')
        ctx['diagnostics'] = self.object.diagnostics.order_by('-date_diagnostic')
        ctx['prescriptions_examens'] = self.object.prescriptions_examens.order_by('-date_heure_prescription')
        ctx['prescriptions_traitement'] = self.object.prescriptions_traitement.order_by('-date_heure')
        return ctx


class VisiteDeleteViewPatient(LoginRequiredMixin, DeleteView):
    model = Visite
    template_name = 'consultations/confirm_delete.html'

    def get_object(self, queryset=None):
        _, obj = _get_patient_objet(Visite, self.kwargs['patient_pk'], self.kwargs['pk'])
        return obj

    def get_success_url(self):
        messages.success(self.request, 'Visite supprimée.')
        return reverse('consultations_patient:patient_consultations',
                       kwargs={'patient_pk': self.kwargs['patient_pk']})

    def form_valid(self, form):
        self.object.delete()
        return redirect(self.get_success_url())


@login_required
def visite_clore_patient(request, patient_pk, pk):
    if request.method != 'POST':
        return redirect('consultations_patient:visite_detail', patient_pk=patient_pk, pk=pk)
    _, visite = _get_patient_objet(Visite, patient_pk, pk)
    conclusion = request.POST.get('conclusion', '')
    decision = request.POST.get('decision', '')
    visite.clore(conclusion=conclusion, decision=decision)
    messages.success(request, 'Visite clôturée.')
    return redirect('consultations_patient:visite_detail', patient_pk=patient_pk, pk=pk)


# ╔════════════════════════════════════════════════════════════╗
# ║  SUIVI — CRUD patient                                      ║
# ╚════════════════════════════════════════════════════════════╝

class SuiviCreateViewPatient(LoginRequiredMixin, CreateView):
    model = SuiviPostHospitalisation
    form_class = SuiviPostHospitalisationFormPatient
    template_name = 'consultations/patient/suivi_form.html'

    def get_patient(self):
        return _get_patient(self.kwargs['patient_pk'])

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['patient'] = self.get_patient()
        return kwargs

    def form_valid(self, form):
        form.instance.patient = self.get_patient()
        form.instance.id_professionnel = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        messages.success(self.request, 'Suivi créé.')
        return reverse('consultations_patient:suivi_detail',
                       kwargs={'patient_pk': self.kwargs['patient_pk'], 'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        patient = self.get_patient()
        ctx.update(_ctx_patient_base(
            patient,
            titre=f"Nouveau suivi — {patient.nom_complet}",
            page_courante='Nouveau suivi',
        ))
        return ctx


class SuiviUpdateViewPatient(LoginRequiredMixin, UpdateView):
    model = SuiviPostHospitalisation
    form_class = SuiviPostHospitalisationFormPatient
    template_name = 'consultations/patient/suivi_form.html'

    def get_patient(self):
        return _get_patient(self.kwargs['patient_pk'])

    def get_object(self, queryset=None):
        _, obj = _get_patient_objet(SuiviPostHospitalisation,
                                    self.kwargs['patient_pk'], self.kwargs['pk'])
        return obj

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['patient'] = self.get_patient()
        return kwargs

    def get_success_url(self):
        messages.success(self.request, 'Suivi modifié.')
        return reverse('consultations_patient:suivi_detail',
                       kwargs={'patient_pk': self.kwargs['patient_pk'], 'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        patient = self.get_patient()
        ctx.update(_ctx_patient_base(
            patient,
            titre=f"Modifier — {self.object}",
            page_courante=str(self.object),
        ))
        return ctx


class SuiviDetailViewPatient(LoginRequiredMixin, DetailView):
    model = SuiviPostHospitalisation
    template_name = 'consultations/patient/suivi_detail.html'

    def get_object(self, queryset=None):
        _, obj = _get_patient_objet(SuiviPostHospitalisation,
                                    self.kwargs['patient_pk'], self.kwargs['pk'])
        return obj

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        patient = _get_patient(self.kwargs['patient_pk'])
        ctx.update(_ctx_patient_base(
            patient,
            titre=str(self.object),
            page_courante=str(self.object),
        ))
        ctx['url_update'] = 'consultations_patient:suivi_update'
        return ctx


class SuiviDeleteViewPatient(LoginRequiredMixin, DeleteView):
    model = SuiviPostHospitalisation
    template_name = 'consultations/confirm_delete.html'

    def get_object(self, queryset=None):
        _, obj = _get_patient_objet(SuiviPostHospitalisation,
                                    self.kwargs['patient_pk'], self.kwargs['pk'])
        return obj

    def get_success_url(self):
        messages.success(self.request, 'Suivi supprimé.')
        return reverse('consultations_patient:patient_consultations',
                       kwargs={'patient_pk': self.kwargs['patient_pk']})

    def form_valid(self, form):
        self.object.delete()
        return redirect(self.get_success_url())

