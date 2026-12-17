"""
Vues web M11 — diagnostics (contexte patient).

URLs : /patients/<patient_pk>/diagnostics/...
"""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.generic import CreateView, DeleteView, DetailView, UpdateView

from patients.models import Patient

from .forms_patient import (
    DiagnosticAdmissionFormPatient, DiagnosticConsultationFormPatient,
)
from .models import DiagnosticAdmission, DiagnosticConsultation


# ╔════════════════════════════════════════════════════════════╗
# ║  UTILITAIRES                                               ║
# ╚════════════════════════════════════════════════════════════╝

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
# ║  PAGE PRINCIPALE — Diagnostics du patient                   ║
# ╚════════════════════════════════════════════════════════════╝

@login_required
def patient_diagnostics(request, patient_pk):
    patient = _get_patient(patient_pk)
    diagnostics_consultation = DiagnosticConsultation.objects.filter(
        patient=patient
    ).select_related('visite').order_by('-date_diagnostic')
    diagnostics_admission = DiagnosticAdmission.objects.filter(
        patient=patient
    ).select_related('admission').order_by('-date_diagnostic')

    return render(request, 'diagnostics/patient/parcours.html', {
        **_ctx_patient_base(
            patient,
            titre=f"Diagnostics — {patient.nom_complet}",
            page_courante='Diagnostics',
        ),
        'diagnostics_consultation': diagnostics_consultation,
        'diagnostics_admission': diagnostics_admission,
    })


# ╔════════════════════════════════════════════════════════════╗
# ║  DIAGNOSTIC CONSULTATION — CRUD patient                    ║
# ╚════════════════════════════════════════════════════════════╝

class DiagnosticConsultationCreateViewPatient(LoginRequiredMixin, CreateView):
    model = DiagnosticConsultation
    form_class = DiagnosticConsultationFormPatient
    template_name = 'diagnostics/patient/consultation_form.html'

    def get_patient(self):
        return _get_patient(self.kwargs['patient_pk'])

    def get_initial(self):
        initial = super().get_initial()
        if 'visite_pk' in self.kwargs:
            initial['visite'] = self.kwargs['visite_pk']
        return initial

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['patient'] = self.get_patient()
        return kwargs

    def form_valid(self, form):
        form.instance.patient = self.get_patient()
        form.instance.id_auteur = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        messages.success(self.request, 'Diagnostic créé.')
        return reverse('diagnostics_patient:diagnostic_consultation_detail',
                       kwargs={'patient_pk': self.kwargs['patient_pk'],
                               'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        patient = self.get_patient()
        ctx.update(_ctx_patient_base(
            patient,
            titre=f"Nouveau diagnostic (consultation) — {patient.nom_complet}",
            page_courante='Nouveau diagnostic',
        ))
        return ctx


class DiagnosticConsultationUpdateViewPatient(LoginRequiredMixin, UpdateView):
    model = DiagnosticConsultation
    form_class = DiagnosticConsultationFormPatient
    template_name = 'diagnostics/patient/consultation_form.html'

    def get_patient(self):
        return _get_patient(self.kwargs['patient_pk'])

    def get_object(self, queryset=None):
        _, obj = _get_patient_objet(DiagnosticConsultation,
                                    self.kwargs['patient_pk'], self.kwargs['pk'])
        return obj

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['patient'] = self.get_patient()
        return kwargs

    def get_success_url(self):
        messages.success(self.request, 'Diagnostic modifié.')
        return reverse('diagnostics_patient:diagnostic_consultation_detail',
                       kwargs={'patient_pk': self.kwargs['patient_pk'],
                               'pk': self.object.pk})


class DiagnosticConsultationDetailViewPatient(LoginRequiredMixin, DetailView):
    model = DiagnosticConsultation
    template_name = 'diagnostics/patient/consultation_detail.html'

    def get_object(self, queryset=None):
        _, obj = _get_patient_objet(DiagnosticConsultation,
                                    self.kwargs['patient_pk'], self.kwargs['pk'])
        return obj

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        patient = _get_patient(self.kwargs['patient_pk'])
        ctx.update(_ctx_patient_base(
            patient,
            titre=self.object.libelle,
            page_courante=self.object.libelle,
        ))
        ctx.update({
            'url_update': 'diagnostics_patient:diagnostic_consultation_update',
            'url_delete': 'diagnostics_patient:diagnostic_consultation_delete',
        })
        return ctx


class DiagnosticConsultationDeleteViewPatient(LoginRequiredMixin, DeleteView):
    model = DiagnosticConsultation
    template_name = 'diagnostics/confirm_delete.html'

    def get_object(self, queryset=None):
        _, obj = _get_patient_objet(DiagnosticConsultation,
                                    self.kwargs['patient_pk'], self.kwargs['pk'])
        return obj

    def get_success_url(self):
        messages.success(self.request, 'Diagnostic supprimé.')
        return reverse('diagnostics_patient:patient_diagnostics',
                       kwargs={'patient_pk': self.kwargs['patient_pk']})

    def form_valid(self, form):
        self.object.delete()
        return redirect(self.get_success_url())


# ╔════════════════════════════════════════════════════════════╗
# ║  DIAGNOSTIC ADMISSION — CRUD patient                       ║
# ╚════════════════════════════════════════════════════════════╝

class DiagnosticAdmissionCreateViewPatient(LoginRequiredMixin, CreateView):
    model = DiagnosticAdmission
    form_class = DiagnosticAdmissionFormPatient
    template_name = 'diagnostics/patient/admission_form.html'

    def get_patient(self):
        return _get_patient(self.kwargs['patient_pk'])

    def get_initial(self):
        initial = super().get_initial()
        if 'admission_pk' in self.kwargs:
            initial['admission'] = self.kwargs['admission_pk']
        return initial

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['patient'] = self.get_patient()
        return kwargs

    def form_valid(self, form):
        form.instance.patient = self.get_patient()
        form.instance.id_auteur = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        messages.success(self.request, 'Diagnostic créé.')
        return reverse('diagnostics_patient:diagnostic_admission_detail',
                       kwargs={'patient_pk': self.kwargs['patient_pk'],
                               'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        patient = self.get_patient()
        ctx.update(_ctx_patient_base(
            patient,
            titre=f"Nouveau diagnostic (admission) — {patient.nom_complet}",
            page_courante='Nouveau diagnostic',
        ))
        return ctx


class DiagnosticAdmissionUpdateViewPatient(LoginRequiredMixin, UpdateView):
    model = DiagnosticAdmission
    form_class = DiagnosticAdmissionFormPatient
    template_name = 'diagnostics/patient/admission_form.html'

    def get_patient(self):
        return _get_patient(self.kwargs['patient_pk'])

    def get_object(self, queryset=None):
        _, obj = _get_patient_objet(DiagnosticAdmission,
                                    self.kwargs['patient_pk'], self.kwargs['pk'])
        return obj

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['patient'] = self.get_patient()
        return kwargs

    def get_success_url(self):
        messages.success(self.request, 'Diagnostic modifié.')
        return reverse('diagnostics_patient:diagnostic_admission_detail',
                       kwargs={'patient_pk': self.kwargs['patient_pk'],
                               'pk': self.object.pk})


class DiagnosticAdmissionDetailViewPatient(LoginRequiredMixin, DetailView):
    model = DiagnosticAdmission
    template_name = 'diagnostics/patient/admission_detail.html'

    def get_object(self, queryset=None):
        _, obj = _get_patient_objet(DiagnosticAdmission,
                                    self.kwargs['patient_pk'], self.kwargs['pk'])
        return obj

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        patient = _get_patient(self.kwargs['patient_pk'])
        ctx.update(_ctx_patient_base(
            patient,
            titre=self.object.libelle,
            page_courante=self.object.libelle,
        ))
        ctx.update({
            'url_update': 'diagnostics_patient:diagnostic_admission_update',
            'url_delete': 'diagnostics_patient:diagnostic_admission_delete',
        })
        return ctx


class DiagnosticAdmissionDeleteViewPatient(LoginRequiredMixin, DeleteView):
    model = DiagnosticAdmission
    template_name = 'diagnostics/confirm_delete.html'

    def get_object(self, queryset=None):
        _, obj = _get_patient_objet(DiagnosticAdmission,
                                    self.kwargs['patient_pk'], self.kwargs['pk'])
        return obj

    def get_success_url(self):
        messages.success(self.request, 'Diagnostic supprimé.')
        return reverse('diagnostics_patient:patient_diagnostics',
                       kwargs={'patient_pk': self.kwargs['patient_pk']})

    def form_valid(self, form):
        self.object.delete()
        return redirect(self.get_success_url())


