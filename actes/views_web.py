"""
Vues web M11 — actes (contexte global).

Stratégie :
- 7 CRUD principaux (PrescriptionExamenConsultation, PrescriptionExamenAdmission,
  PrescriptionTraitement, TraitementItemTemplate, Protocole, TraitementItemInstance,
  SuiviTraitement)
- Les items d'examen et items de traitement sont gérés en inline dans le parent
  (via formset dans le formulaire)
- Les résultats d'examen sont édités via une vue dédiée
- SuiviTraitement a une page dédiée (liste + update)
"""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.generic import (
    CreateView, DeleteView, DetailView, ListView, UpdateView,
)

from core.forms import SearchForm
from core.imports import (
    executer_import, exporter_csv, exporter_lignes, exporter_xlsx, valider_import,
)

from .forms import (
    ExamenItemConsultationFormSet, ExamenItemAdmissionFormSet,
    ExamenItemResultatConsultationForm, ExamenItemResultatAdmissionForm,
    PrelevementExamenConsultationFormSet, PrelevementExamenAdmissionFormSet,
    PrescriptionExamenConsultationForm, PrescriptionExamenAdmissionForm,
    PrescriptionTraitementForm, ProtocoleForm, ProtocoleItemFormSet,
    SuiviTraitementForm, TraitementItemInstanceForm, TraitementItemInstanceFormSet,
    TraitementItemTemplateForm,
    ImportFileForm, ExportForm,
    PrescriptionExamenConsultationImportForm, PrescriptionExamenAdmissionImportForm,
    TraitementItemTemplateImportForm, ProtocoleImportForm,
    FK_CONFIG, COLONNES_IMPORT_EXPORT, ORDRE_EXPORT, exemple_ligne_pour,
)
from .models import (
    ExamenItemAdmission, ExamenItemConsultation,
    ExamenItemResultatAdmission, ExamenItemResultatConsultation,
    PrescriptionExamenAdmission, PrescriptionExamenConsultation,
    PrescriptionTraitement, Protocole, SuiviTraitement,
    TraitementItemInstance, TraitementItemTemplate,
)


# ╔════════════════════════════════════════════════════════════╗
# ║  ACCUEIL                                                   ║
# ╚════════════════════════════════════════════════════════════╝

@login_required
def accueil(request):
    return render(request, 'actes/accueil.html', {
        'titre': 'Actes',
        'breadcrumb': [('Actes', None)],
        'stats': {
            'prescriptions_examens_consultation': PrescriptionExamenConsultation.objects.count(),
            'prescriptions_examens_admission': PrescriptionExamenAdmission.objects.count(),
            'prescriptions_traitement': PrescriptionTraitement.objects.count(),
            'templates': TraitementItemTemplate.objects.count(),
            'protocoles': Protocole.objects.count(),
            'suivis': SuiviTraitement.objects.count(),
        },
    })


# ╔════════════════════════════════════════════════════════════╗
# ║  PRESCRIPTION EXAMEN CONSULTATION — CRUD                   ║
# ╚════════════════════════════════════════════════════════════╝

class PrescriptionExamenConsultationListView(LoginRequiredMixin, ListView):
    model = PrescriptionExamenConsultation
    template_name = 'actes/prescription_examen_consultation_liste.html'
    paginate_by = 25
    ordering = ('-date_heure_prescription',)

    def get_queryset(self):
        qs = PrescriptionExamenConsultation.objects.select_related('patient')
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(
                Q(patient__numero_patient__icontains=q)
                | Q(patient__nom__icontains=q)
                | Q(indication__icontains=q)
            )
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'form_recherche': SearchForm(self.request.GET or None),
            'q': self.request.GET.get('q', ''),
            'titre': 'Prescriptions d\'examen (consultation)',
            'url_create': 'actes_web:pec_create',
            'url_update': 'actes_web:pec_update',
            'url_delete': 'actes_web:pec_delete',
            'url_detail': 'actes_web:pec_detail',
            'url_import': 'actes_web:pec_import',
            'url_export': 'actes_web:pec_export',
            'breadcrumb': [('Actes', reverse('actes_web:accueil')),
                           ('Examens (consultation)', None)],
        })
        return ctx


class PrescriptionExamenConsultationCreateView(LoginRequiredMixin, CreateView):
    model = PrescriptionExamenConsultation
    form_class = PrescriptionExamenConsultationForm
    template_name = 'actes/prescription_examen_consultation_form.html'

    def get_initial(self):
        initial = super().get_initial()
        if 'visite_pk' in self.kwargs:
            initial['visite'] = self.kwargs['visite_pk']
        return initial

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = 'Nouvelle prescription d\'examen (consultation)'
        ctx['url_retour'] = reverse('actes_web:pec_liste')
        if self.request.method == 'POST':
            ctx['items_formset'] = ExamenItemConsultationFormSet(self.request.POST, instance=getattr(self, 'object', None))
            ctx['prelevements_formset'] = PrelevementExamenConsultationFormSet(self.request.POST, instance=getattr(self, 'object', None))
        else:
            ctx['items_formset'] = ExamenItemConsultationFormSet(instance=None)
            ctx['prelevements_formset'] = PrelevementExamenConsultationFormSet(instance=None)
        return ctx

    def form_valid(self, form):
        form.instance.id_prescripteur = self.request.user
        self.object = form.save()
        items_fs = ExamenItemConsultationFormSet(self.request.POST, instance=self.object)
        prelev_fs = PrelevementExamenConsultationFormSet(self.request.POST, instance=self.object)
        if not items_fs.is_valid() or not prelev_fs.is_valid():
            return self.render_to_response(self.get_context_data(
                form=form, items_formset=items_fs, prelevements_formset=prelev_fs,
            ))
        items_fs.save()
        prelev_fs.save()
        messages.success(self.request, 'Prescription créée.')
        return HttpResponseRedirect(self.get_success_url())

    def get_success_url(self):
        return reverse('actes_web:pec_detail', kwargs={'pk': self.object.pk})


class PrescriptionExamenConsultationUpdateView(LoginRequiredMixin, UpdateView):
    model = PrescriptionExamenConsultation
    form_class = PrescriptionExamenConsultationForm
    template_name = 'actes/prescription_examen_consultation_form.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = f'Modifier — {self.object}'
        ctx['url_retour'] = reverse('actes_web:pec_detail', args=[self.object.pk])
        if self.request.method == 'POST':
            ctx['items_formset'] = ExamenItemConsultationFormSet(self.request.POST, instance=self.object)
            ctx['prelevements_formset'] = PrelevementExamenConsultationFormSet(self.request.POST, instance=self.object)
        else:
            ctx['items_formset'] = ExamenItemConsultationFormSet(instance=self.object)
            ctx['prelevements_formset'] = PrelevementExamenConsultationFormSet(instance=self.object)
        return ctx

    def form_valid(self, form):
        self.object = form.save()
        items_fs = ExamenItemConsultationFormSet(self.request.POST, instance=self.object)
        prelev_fs = PrelevementExamenConsultationFormSet(self.request.POST, instance=self.object)
        if not items_fs.is_valid() or not prelev_fs.is_valid():
            return self.render_to_response(self.get_context_data(
                form=form, items_formset=items_fs, prelevements_formset=prelev_fs,
            ))
        items_fs.save()
        prelev_fs.save()
        messages.success(self.request, 'Prescription modifiée.')
        return HttpResponseRedirect(self.get_success_url())

    def get_success_url(self):
        return reverse('actes_web:pec_detail', kwargs={'pk': self.object.pk})


class PrescriptionExamenConsultationDeleteView(LoginRequiredMixin, DeleteView):
    model = PrescriptionExamenConsultation
    template_name = 'actes/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, 'Prescription supprimée.')
        return reverse_lazy('actes_web:pec_liste')

    def form_valid(self, form):
        self.object.delete()
        return HttpResponseRedirect(self.get_success_url())


class PrescriptionExamenConsultationDetailView(LoginRequiredMixin, DetailView):
    model = PrescriptionExamenConsultation
    template_name = 'actes/prescription_examen_consultation_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = str(self.object)
        ctx['url_retour'] = reverse('actes_web:pec_liste')
        ctx['items'] = self.object.items.select_related().order_by('nom')
        ctx['prelevements'] = self.object.prelevements.order_by('-date_heure')
        return ctx


# ╔════════════════════════════════════════════════════════════╗
# ║  PRESCRIPTION EXAMEN ADMISSION — CRUD                      ║
# ╚════════════════════════════════════════════════════════════╝

class PrescriptionExamenAdmissionListView(LoginRequiredMixin, ListView):
    model = PrescriptionExamenAdmission
    template_name = 'actes/prescription_examen_admission_liste.html'
    paginate_by = 25
    ordering = ('-date_heure_prescription',)

    def get_queryset(self):
        qs = PrescriptionExamenAdmission.objects.select_related('patient')
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(
                Q(patient__numero_patient__icontains=q)
                | Q(patient__nom__icontains=q)
                | Q(indication__icontains=q)
            )
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'form_recherche': SearchForm(self.request.GET or None),
            'q': self.request.GET.get('q', ''),
            'titre': 'Prescriptions d\'examen (admission)',
            'url_create': 'actes_web:pea_create',
            'url_update': 'actes_web:pea_update',
            'url_delete': 'actes_web:pea_delete',
            'url_detail': 'actes_web:pea_detail',
            'url_import': 'actes_web:pea_import',
            'url_export': 'actes_web:pea_export',
            'breadcrumb': [('Actes', reverse('actes_web:accueil')),
                           ('Examens (admission)', None)],
        })
        return ctx


class PrescriptionExamenAdmissionCreateView(LoginRequiredMixin, CreateView):
    model = PrescriptionExamenAdmission
    form_class = PrescriptionExamenAdmissionForm
    template_name = 'actes/prescription_examen_admission_form.html'

    def get_initial(self):
        initial = super().get_initial()
        if 'admission_pk' in self.kwargs:
            initial['admission'] = self.kwargs['admission_pk']
        return initial

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = 'Nouvelle prescription d\'examen (admission)'
        ctx['url_retour'] = reverse('actes_web:pea_liste')
        if self.request.method == 'POST':
            ctx['items_formset'] = ExamenItemAdmissionFormSet(self.request.POST, instance=getattr(self, 'object', None))
            ctx['prelevements_formset'] = PrelevementExamenAdmissionFormSet(self.request.POST, instance=getattr(self, 'object', None))
        else:
            ctx['items_formset'] = ExamenItemAdmissionFormSet(instance=None)
            ctx['prelevements_formset'] = PrelevementExamenAdmissionFormSet(instance=None)
        return ctx

    def form_valid(self, form):
        form.instance.id_prescripteur = self.request.user
        self.object = form.save()
        items_fs = ExamenItemAdmissionFormSet(self.request.POST, instance=self.object)
        prelev_fs = PrelevementExamenAdmissionFormSet(self.request.POST, instance=self.object)
        if not items_fs.is_valid() or not prelev_fs.is_valid():
            return self.render_to_response(self.get_context_data(
                form=form, items_formset=items_fs, prelevements_formset=prelev_fs,
            ))
        items_fs.save()
        prelev_fs.save()
        messages.success(self.request, 'Prescription créée.')
        return HttpResponseRedirect(self.get_success_url())

    def get_success_url(self):
        return reverse('actes_web:pea_detail', kwargs={'pk': self.object.pk})


class PrescriptionExamenAdmissionUpdateView(LoginRequiredMixin, UpdateView):
    model = PrescriptionExamenAdmission
    form_class = PrescriptionExamenAdmissionForm
    template_name = 'actes/prescription_examen_admission_form.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = f'Modifier — {self.object}'
        ctx['url_retour'] = reverse('actes_web:pea_detail', args=[self.object.pk])
        if self.request.method == 'POST':
            ctx['items_formset'] = ExamenItemAdmissionFormSet(self.request.POST, instance=self.object)
            ctx['prelevements_formset'] = PrelevementExamenAdmissionFormSet(self.request.POST, instance=self.object)
        else:
            ctx['items_formset'] = ExamenItemAdmissionFormSet(instance=self.object)
            ctx['prelevements_formset'] = PrelevementExamenAdmissionFormSet(instance=self.object)
        return ctx

    def form_valid(self, form):
        self.object = form.save()
        items_fs = ExamenItemAdmissionFormSet(self.request.POST, instance=self.object)
        prelev_fs = PrelevementExamenAdmissionFormSet(self.request.POST, instance=self.object)
        if not items_fs.is_valid() or not prelev_fs.is_valid():
            return self.render_to_response(self.get_context_data(
                form=form, items_formset=items_fs, prelevements_formset=prelev_fs,
            ))
        items_fs.save()
        prelev_fs.save()
        messages.success(self.request, 'Prescription modifiée.')
        return HttpResponseRedirect(self.get_success_url())

    def get_success_url(self):
        return reverse('actes_web:pea_detail', kwargs={'pk': self.object.pk})


class PrescriptionExamenAdmissionDeleteView(LoginRequiredMixin, DeleteView):
    model = PrescriptionExamenAdmission
    template_name = 'actes/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, 'Prescription supprimée.')
        return reverse_lazy('actes_web:pea_liste')

    def form_valid(self, form):
        self.object.delete()
        return HttpResponseRedirect(self.get_success_url())


class PrescriptionExamenAdmissionDetailView(LoginRequiredMixin, DetailView):
    model = PrescriptionExamenAdmission
    template_name = 'actes/prescription_examen_admission_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = str(self.object)
        ctx['url_retour'] = reverse('actes_web:pea_liste')
        ctx['items'] = self.object.items.select_related().order_by('nom')
        ctx['prelevements'] = self.object.prelevements.order_by('-date_heure')
        return ctx


# ╔════════════════════════════════════════════════════════════╗
# ║  PRÉLÈVEMENT — CRUD (édition directe depuis le détail)     ║
# ╚════════════════════════════════════════════════════════════╝

# (les prélèvements sont gérés en inline dans le formulaire de prescription,
#  mais on peut aussi les éditer individuellement — voir URLs)


# ╔════════════════════════════════════════════════════════════╗
# ║  RÉSULTAT EXAMEN — vue dédiée (edit)                        ║
# ╚════════════════════════════════════════════════════════════╝

class ExamenItemResultatConsultationUpdateView(LoginRequiredMixin, UpdateView):
    model = ExamenItemResultatConsultation
    form_class = ExamenItemResultatConsultationForm
    template_name = 'actes/resultat_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Résultat enregistré.')
        return reverse('actes_web:pec_detail',
                       kwargs={'pk': self.object.examen_item.prescription.pk})


class ExamenItemResultatAdmissionUpdateView(LoginRequiredMixin, UpdateView):
    model = ExamenItemResultatAdmission
    form_class = ExamenItemResultatAdmissionForm
    template_name = 'actes/resultat_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Résultat enregistré.')
        return reverse('actes_web:pea_detail',
                       kwargs={'pk': self.object.examen_item.prescription.pk})


# ╔════════════════════════════════════════════════════════════╗
# ║  PRESCRIPTION TRAITEMENT — CRUD                            ║
# ╚════════════════════════════════════════════════════════════╝

class PrescriptionTraitementListView(LoginRequiredMixin, ListView):
    model = PrescriptionTraitement
    template_name = 'actes/prescription_traitement_liste.html'
    paginate_by = 25
    ordering = ('-date_heure',)

    def get_queryset(self):
        qs = PrescriptionTraitement.objects.select_related('patient')
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(
                Q(patient__numero_patient__icontains=q)
                | Q(patient__nom__icontains=q)
            )
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'form_recherche': SearchForm(self.request.GET or None),
            'q': self.request.GET.get('q', ''),
            'titre': 'Prescriptions de traitement',
            'url_create': 'actes_web:pt_create',
            'url_update': 'actes_web:pt_update',
            'url_delete': 'actes_web:pt_delete',
            'url_detail': 'actes_web:pt_detail',
            'breadcrumb': [('Actes', reverse('actes_web:accueil')),
                           ('Traitements', None)],
        })
        return ctx


class PrescriptionTraitementCreateView(LoginRequiredMixin, CreateView):
    model = PrescriptionTraitement
    form_class = PrescriptionTraitementForm
    template_name = 'actes/prescription_traitement_form.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = 'Nouvelle prescription de traitement'
        ctx['url_retour'] = reverse('actes_web:pt_liste')
        if self.request.method == 'POST':
            ctx['items_formset'] = TraitementItemInstanceFormSet(self.request.POST, instance=getattr(self, 'object', None))
        else:
            ctx['items_formset'] = TraitementItemInstanceFormSet(instance=None)
        return ctx

    def form_valid(self, form):
        form.instance.id_prescripteur = self.request.user
        self.object = form.save()
        items_fs = TraitementItemInstanceFormSet(self.request.POST, instance=self.object)
        if not items_fs.is_valid():
            return self.render_to_response(self.get_context_data(form=form, items_formset=items_fs))
        items_fs.save()
        messages.success(self.request, 'Prescription créée.')
        return HttpResponseRedirect(self.get_success_url())

    def get_success_url(self):
        return reverse('actes_web:pt_detail', kwargs={'pk': self.object.pk})


class PrescriptionTraitementUpdateView(LoginRequiredMixin, UpdateView):
    model = PrescriptionTraitement
    form_class = PrescriptionTraitementForm
    template_name = 'actes/prescription_traitement_form.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = f'Modifier — {self.object}'
        ctx['url_retour'] = reverse('actes_web:pt_detail', args=[self.object.pk])
        if self.request.method == 'POST':
            ctx['items_formset'] = TraitementItemInstanceFormSet(self.request.POST, instance=self.object)
        else:
            ctx['items_formset'] = TraitementItemInstanceFormSet(instance=self.object)
        return ctx

    def form_valid(self, form):
        self.object = form.save()
        items_fs = TraitementItemInstanceFormSet(self.request.POST, instance=self.object)
        if not items_fs.is_valid():
            return self.render_to_response(self.get_context_data(form=form, items_formset=items_fs))
        items_fs.save()
        messages.success(self.request, 'Prescription modifiée.')
        return HttpResponseRedirect(self.get_success_url())

    def get_success_url(self):
        return reverse('actes_web:pt_detail', kwargs={'pk': self.object.pk})


class PrescriptionTraitementDeleteView(LoginRequiredMixin, DeleteView):
    model = PrescriptionTraitement
    template_name = 'actes/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, 'Prescription supprimée.')
        return reverse_lazy('actes_web:pt_liste')

    def form_valid(self, form):
        self.object.delete()
        return HttpResponseRedirect(self.get_success_url())


class PrescriptionTraitementDetailView(LoginRequiredMixin, DetailView):
    model = PrescriptionTraitement
    template_name = 'actes/prescription_traitement_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = str(self.object)
        ctx['url_retour'] = reverse('actes_web:pt_liste')
        ctx['items'] = self.object.items.select_related().order_by('nom')
        return ctx


# ╔════════════════════════════════════════════════════════════╗
# ║  TRAITEMENT TEMPLATE — CRUD (bibliothèque)                 ║
# ╚════════════════════════════════════════════════════════════╝

class TraitementItemTemplateListView(LoginRequiredMixin, ListView):
    model = TraitementItemTemplate
    template_name = 'actes/traitement_template_liste.html'
    paginate_by = 25
    ordering = ('categorie', 'nom', '-version')

    def get_queryset(self):
        qs = TraitementItemTemplate.objects.all()
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(Q(nom__icontains=q) | Q(dosage__icontains=q))
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'form_recherche': SearchForm(self.request.GET or None),
            'q': self.request.GET.get('q', ''),
            'titre': 'Templates de traitement',
            'url_create': 'actes_web:tt_create',
            'url_update': 'actes_web:tt_update',
            'url_delete': 'actes_web:tt_delete',
            'url_detail': 'actes_web:tt_detail',
            'url_import': 'actes_web:tt_import',
            'url_export': 'actes_web:tt_export',
            'breadcrumb': [('Actes', reverse('actes_web:accueil')),
                           ('Templates', None)],
        })
        return ctx


class TraitementItemTemplateCreateView(LoginRequiredMixin, CreateView):
    model = TraitementItemTemplate
    form_class = TraitementItemTemplateForm
    template_name = 'actes/traitement_template_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Template créé.')
        return reverse_lazy('actes_web:tt_liste')


class TraitementItemTemplateUpdateView(LoginRequiredMixin, UpdateView):
    model = TraitementItemTemplate
    form_class = TraitementItemTemplateForm
    template_name = 'actes/traitement_template_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Template modifié.')
        return reverse_lazy('actes_web:tt_liste')


class TraitementItemTemplateDeleteView(LoginRequiredMixin, DeleteView):
    model = TraitementItemTemplate
    template_name = 'actes/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, 'Template supprimé.')
        return reverse_lazy('actes_web:tt_liste')

    def form_valid(self, form):
        self.object.delete()
        return HttpResponseRedirect(self.get_success_url())


class TraitementItemTemplateDetailView(LoginRequiredMixin, DetailView):
    model = TraitementItemTemplate
    template_name = 'actes/traitement_template_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = str(self.object)
        ctx['url_retour'] = reverse('actes_web:tt_liste')
        return ctx


# ╔════════════════════════════════════════════════════════════╗
# ║  PROTOCOLE — CRUD                                          ║
# ╚════════════════════════════════════════════════════════════╝

class ProtocoleListView(LoginRequiredMixin, ListView):
    model = Protocole
    template_name = 'actes/protocole_liste.html'
    paginate_by = 25
    ordering = ('categorie', 'nom')

    def get_queryset(self):
        qs = Protocole.objects.all()
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(Q(nom__icontains=q) | Q(description__icontains=q))
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'form_recherche': SearchForm(self.request.GET or None),
            'q': self.request.GET.get('q', ''),
            'titre': 'Protocoles',
            'url_create': 'actes_web:protocole_create',
            'url_update': 'actes_web:protocole_update',
            'url_delete': 'actes_web:protocole_delete',
            'url_detail': 'actes_web:protocole_detail',
            'url_import': 'actes_web:protocole_import',
            'url_export': 'actes_web:protocole_export',
            'breadcrumb': [('Actes', reverse('actes_web:accueil')),
                           ('Protocoles', None)],
        })
        return ctx


class ProtocoleCreateView(LoginRequiredMixin, CreateView):
    model = Protocole
    form_class = ProtocoleForm
    template_name = 'actes/protocole_form.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = 'Nouveau protocole'
        ctx['url_retour'] = reverse('actes_web:protocole_liste')
        if self.request.method == 'POST':
            ctx['items_formset'] = ProtocoleItemFormSet(self.request.POST, instance=getattr(self, 'object', None))
        else:
            ctx['items_formset'] = ProtocoleItemFormSet(instance=None)
        return ctx

    def form_valid(self, form):
        self.object = form.save()
        items_fs = ProtocoleItemFormSet(self.request.POST, instance=self.object)
        if not items_fs.is_valid():
            return self.render_to_response(self.get_context_data(form=form, items_formset=items_fs))
        items_fs.save()
        messages.success(self.request, 'Protocole créé.')
        return HttpResponseRedirect(self.get_success_url())

    def get_success_url(self):
        return reverse('actes_web:protocole_detail', kwargs={'pk': self.object.pk})


class ProtocoleUpdateView(LoginRequiredMixin, UpdateView):
    model = Protocole
    form_class = ProtocoleForm
    template_name = 'actes/protocole_form.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = f'Modifier — {self.object}'
        ctx['url_retour'] = reverse('actes_web:protocole_detail', args=[self.object.pk])
        if self.request.method == 'POST':
            ctx['items_formset'] = ProtocoleItemFormSet(self.request.POST, instance=self.object)
        else:
            ctx['items_formset'] = ProtocoleItemFormSet(instance=self.object)
        return ctx

    def form_valid(self, form):
        self.object = form.save()
        items_fs = ProtocoleItemFormSet(self.request.POST, instance=self.object)
        if not items_fs.is_valid():
            return self.render_to_response(self.get_context_data(form=form, items_formset=items_fs))
        items_fs.save()
        messages.success(self.request, 'Protocole modifié.')
        return HttpResponseRedirect(self.get_success_url())

    def get_success_url(self):
        return reverse('actes_web:protocole_detail', kwargs={'pk': self.object.pk})


class ProtocoleDeleteView(LoginRequiredMixin, DeleteView):
    model = Protocole
    template_name = 'actes/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, 'Protocole supprimé.')
        return reverse_lazy('actes_web:protocole_liste')

    def form_valid(self, form):
        self.object.delete()
        return HttpResponseRedirect(self.get_success_url())


class ProtocoleDetailView(LoginRequiredMixin, DetailView):
    model = Protocole
    template_name = 'actes/protocole_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = str(self.object)
        ctx['url_retour'] = reverse('actes_web:protocole_liste')
        ctx['items'] = self.object.items.select_related('template').order_by('ordre')
        return ctx


# ╔════════════════════════════════════════════════════════════╗
# ║  SUIVI DE TRAITEMENT — page dédiée                         ║
# ╚════════════════════════════════════════════════════════════╝

class SuiviTraitementListView(LoginRequiredMixin, ListView):
    model = SuiviTraitement
    template_name = 'actes/suivi_traitement_liste.html'
    paginate_by = 50
    ordering = ('-date_heure_prevue',)

    def get_queryset(self):
        qs = SuiviTraitement.objects.select_related('item_instance__prescription__patient')
        item_id = self.request.GET.get('item')
        if item_id:
            qs = qs.filter(item_instance_id=item_id)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': 'Suivi de traitement',
            'url_retour': reverse('actes_web:accueil'),
            'url_update': 'actes_web:suivi_update',
            'url_create': 'actes_web:suivi_create',
            'breadcrumb': [('Actes', reverse('actes_web:accueil')),
                           ('Suivi', None)],
        })
        return ctx


class SuiviTraitementCreateView(LoginRequiredMixin, CreateView):
    model = SuiviTraitement
    form_class = SuiviTraitementForm
    template_name = 'actes/suivi_traitement_form.html'

    def get_initial(self):
        initial = super().get_initial()
        if 'item_pk' in self.kwargs:
            initial['item_instance'] = self.kwargs['item_pk']
        return initial

    def form_valid(self, form):
        form.instance.id_professionnel = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        messages.success(self.request, 'Suivi enregistré.')
        return reverse('actes_web:suivi_liste')


class SuiviTraitementUpdateView(LoginRequiredMixin, UpdateView):
    model = SuiviTraitement
    form_class = SuiviTraitementForm
    template_name = 'actes/suivi_traitement_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Suivi mis à jour.')
        return reverse('actes_web:suivi_liste')


# ╔════════════════════════════════════════════════════════════╗
# ║  IMPORT / EXPORT                                           ║
# ╚════════════════════════════════════════════════════════════╝

def _vue_import(request, *, modele, form_class, titre, url_liste_name,
                modele_label, config_fk=None):
    colonnes = COLONNES_IMPORT_EXPORT[modele_label]
    ctx = {
        'titre': titre,
        'url_retour': url_liste_name,
        'colonnes_exemple': [nom for _, nom in colonnes],
        'exemple_ligne': exemple_ligne_pour(modele_label),
        'breadcrumb': [(titre, url_liste_name), ('Importer', None)],
    }
    if request.method == 'POST':
        form = ImportFileForm(request.POST, request.FILES)
        if form.is_valid():
            fichier = form.cleaned_data['fichier']
            mode = form.cleaned_data['mode']
            try:
                if mode == 'valider':
                    rapport = valider_import(fichier, form_class, config_fk=config_fk)
                else:
                    rapport = executer_import(fichier, form_class, config_fk=config_fk)
                    if rapport.tous_valides:
                        messages.success(request, f'{rapport.nb_valides} ligne(s) importée(s).')
                    else:
                        messages.warning(request, f'{rapport.nb_valides} importée(s), {rapport.nb_invalides} en erreur.')
                return render(request, 'actes/import.html', {**ctx, 'form': form, 'rapport': rapport})
            except Exception as e:
                messages.error(request, f'Erreur : {e}')
    else:
        form = ImportFileForm()
    return render(request, 'actes/import.html', {**ctx, 'form': form})


def _vue_export(request, *, modele, modele_label, prefixe, url_liste_name):
    colonnes = COLONNES_IMPORT_EXPORT[modele_label]
    if request.method == 'POST':
        form = ExportForm(request.POST)
        if form.is_valid():
            fmt = form.cleaned_data['format']
            qs = modele.objects.all()
            ordre = ORDRE_EXPORT.get(modele_label)
            if ordre:
                qs = qs.order_by(*ordre)
            lignes = exporter_lignes(qs, colonnes)
            noms = [nom for _, nom in colonnes]
            if fmt == 'csv':
                contenu = exporter_csv(lignes, noms)
                resp = HttpResponse(contenu, content_type='text/csv; charset=utf-8-sig')
                resp['Content-Disposition'] = f'attachment; filename="{prefixe}.csv"'
            else:
                contenu = exporter_xlsx(lignes, noms)
                resp = HttpResponse(
                    contenu,
                    content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                )
                resp['Content-Disposition'] = f'attachment; filename="{prefixe}.xlsx"'
            return resp
    else:
        form = ExportForm()
    return render(request, 'actes/export.html', {
        'form': form,
        'titre': f'Exporter — {modele._meta.verbose_name_plural}',
        'url_retour': url_liste_name,
        'colonnes': [nom for _, nom in colonnes],
        'breadcrumb': [(modele._meta.verbose_name_plural, url_liste_name), ('Exporter', None)],
    })


@login_required
def pec_import(request):
    return _vue_import(request, modele=PrescriptionExamenConsultation,
                       form_class=PrescriptionExamenConsultationImportForm,
                       titre='Examens (consultation)',
                       url_liste_name='actes_web:pec_liste',
                       modele_label='PrescriptionExamenConsultation',
                       config_fk=FK_CONFIG['PrescriptionExamenConsultation'])


@login_required
def pec_export(request):
    return _vue_export(request, modele=PrescriptionExamenConsultation,
                       modele_label='PrescriptionExamenConsultation',
                       prefixe='pec', url_liste_name='actes_web:pec_liste')


@login_required
def pea_import(request):
    return _vue_import(request, modele=PrescriptionExamenAdmission,
                       form_class=PrescriptionExamenAdmissionImportForm,
                       titre='Examens (admission)',
                       url_liste_name='actes_web:pea_liste',
                       modele_label='PrescriptionExamenAdmission',
                       config_fk=FK_CONFIG['PrescriptionExamenAdmission'])


@login_required
def pea_export(request):
    return _vue_export(request, modele=PrescriptionExamenAdmission,
                       modele_label='PrescriptionExamenAdmission',
                       prefixe='pea', url_liste_name='actes_web:pea_liste')


@login_required
def tt_import(request):
    return _vue_import(request, modele=TraitementItemTemplate,
                       form_class=TraitementItemTemplateImportForm,
                       titre='Templates de traitement',
                       url_liste_name='actes_web:tt_liste',
                       modele_label='TraitementItemTemplate',
                       config_fk=FK_CONFIG['TraitementItemTemplate'])


@login_required
def tt_export(request):
    return _vue_export(request, modele=TraitementItemTemplate,
                       modele_label='TraitementItemTemplate',
                       prefixe='tt', url_liste_name='actes_web:tt_liste')


@login_required
def protocole_import(request):
    return _vue_import(request, modele=Protocole,
                       form_class=ProtocoleImportForm,
                       titre='Protocoles',
                       url_liste_name='actes_web:protocole_liste',
                       modele_label='Protocole',
                       config_fk=FK_CONFIG['Protocole'])


@login_required
def protocole_export(request):
    return _vue_export(request, modele=Protocole,
                       modele_label='Protocole',
                       prefixe='protocoles',
                       url_liste_name='actes_web:protocole_liste')


