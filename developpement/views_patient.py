from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, UpdateView, DeleteView
from django.db import transaction
from patients.models import Patient
from .models import (DeveloppementPsychomoteur, DeveloppementStaturoPonderal, 
                     TannerGarcon, TannerFille, DeveloppementLangage, 
                     DeveloppementMotricite, DeveloppementPrehension, 
                     DeveloppementRelationnel, TannerGarconPoilsPubiens, 
                     TannerGarconGenital, TannerFillePoilsPubiens, 
                     TannerFilleSeins, TannerFilleMenarche)
from .forms_patient import (DPMPatientForm, StaturoPatientForm, TannerGarconPatientForm, TannerFillePatientForm)
from .views_web import _extraire_reponses_dpm, _extraire_reponses_tanner
from .forms import GRILLE_DPM
from .constants import GRILLE_TANNER_GARCON, GRILLE_TANNER_FILLE, TRANCHES_AGE_DPM

class DevPatientBaseMixin:
    def dispatch(self, request, *args, **kwargs):
        self.patient = get_object_or_404(Patient, pk=kwargs.get('patient_pk'))
        return super().dispatch(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['patient'] = self.patient
        return ctx

    def get_success_url(self):
        from django.contrib import messages
        messages.success(self.request, "Enregistrement réussi.")
        return reverse_lazy('patients_web:patient_detail', kwargs={'pk': self.patient.pk}) + '?onglet=developpement'

# --- DPM ---
class DPMPatientCreateView(DevPatientBaseMixin, CreateView):
    model = DeveloppementPsychomoteur
    form_class = DPMPatientForm
    template_name = 'developpement/dpm_form.html'
    
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['grille_dpm'] = GRILLE_DPM
        ctx['tranches'] = TRANCHES_AGE_DPM
        ctx['reponses'] = {}
        return ctx

    def form_valid(self, form):
        with transaction.atomic():
            form.instance.patient = self.patient
            form.instance.cree_par = self.request.user
            self.object = form.save()
            for domaine, model in [('langage', DeveloppementLangage), ('motricite', DeveloppementMotricite), 
                                   ('prehension', DeveloppementPrehension), ('relationnel', DeveloppementRelationnel)]:
                model.objects.create(dpm=self.object, reponses=_extraire_reponses_dpm(self.request, domaine))
        return redirect(self.get_success_url())

class DPMPatientUpdateView(DevPatientBaseMixin, UpdateView):
    model = DeveloppementPsychomoteur
    form_class = DPMPatientForm
    template_name = 'developpement/dpm_form.html'
    # Idem form_valid (avec update_or_create au lieu de create)

# --- Staturo ---
class StaturoPatientCreateView(DevPatientBaseMixin, CreateView):
    model = DeveloppementStaturoPonderal
    form_class = StaturoPatientForm
    template_name = 'developpement/staturo_form.html'
    def form_valid(self, form):
        form.instance.patient = self.patient
        form.instance.cree_par = self.request.user
        return super().form_valid(form)


# --- Tanner G ---
class TannerGarconPatientCreateView(DevPatientBaseMixin, CreateView):
    model = TannerGarcon
    form_class = TannerGarconPatientForm
    template_name = 'developpement/tanner_garcon_form.html'
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['grille'] = GRILLE_TANNER_GARCON
        return ctx
    def form_valid(self, form):
        with transaction.atomic():
            form.instance.patient = self.patient
            form.instance.cree_par = self.request.user
            self.object = form.save()
            TannerGarconPoilsPubiens.objects.create(tanner=self.object, reponses=_extraire_reponses_tanner(self.request, 'poils_pubiens', GRILLE_TANNER_GARCON['poils_pubiens']))
            TannerGarconGenital.objects.create(tanner=self.object, reponses=_extraire_reponses_tanner(self.request, 'genital', GRILLE_TANNER_GARCON['genital']))
        return redirect(self.get_success_url())


# --- Tanner F ---

class TannerFillePatientCreateView(DevPatientBaseMixin, CreateView):
    model = TannerFille
    form_class = TannerFillePatientForm
    template_name = 'developpement/tanner_fille_form.html'
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['grille'] = GRILLE_TANNER_GARCON
        return ctx
    def form_valid(self, form):
        with transaction.atomic():
            form.instance.patient = self.patient
            form.instance.cree_par = self.request.user
            self.object = form.save()
            TannerFillePoilsPubiens.objects.create(tanner=self.object, reponses=_extraire_reponses_tanner(self.request, 'poils_pubiens', GRILLE_TANNER_FILLE['poils_pubiens']))
            TannerFilleSeins.objects.create(tanner=self.object, reponses=_extraire_reponses_tanner(self.request, 'genital', GRILLE_TANNER_GARCON['seins']))
            
            menarche_val = self.request.POST.get('menarche', 'non')
            date_men = self.request.POST.get('date_menarche') or None
            TannerFilleMenarche.objects.create(
                tanner=self.object, menarche=menarche_val, date_menarche=date_men,
            )
            
        return redirect(self.get_success_url())