"""
Vues web M11 — diagnostics (contexte global).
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
    DiagnosticConsultationForm, DiagnosticAdmissionForm,
    DiagnosticConsultationImportForm, DiagnosticAdmissionImportForm,
    ImportFileForm, ExportForm,
    FK_CONFIG, COLONNES_IMPORT_EXPORT, ORDRE_EXPORT, exemple_ligne_pour,
)
from .models import DiagnosticAdmission, DiagnosticConsultation


# ╔════════════════════════════════════════════════════════════╗
# ║  ACCUEIL                                                   ║
# ╚════════════════════════════════════════════════════════════╝

@login_required
def accueil(request):
    return render(request, 'diagnostics/accueil.html', {
        'titre': 'Diagnostics',
        'breadcrumb': [('Diagnostics', None)],
        'stats': {
            'consultation': DiagnosticConsultation.objects.count(),
            'admission': DiagnosticAdmission.objects.count(),
            'confirmes': (
                DiagnosticConsultation.objects.filter(statut='confirme').count()
                + DiagnosticAdmission.objects.filter(statut='confirme').count()
            ),
        },
    })


# ╔════════════════════════════════════════════════════════════╗
# ║  DIAGNOSTIC CONSULTATION — CRUD                            ║
# ╚════════════════════════════════════════════════════════════╝

class DiagnosticConsultationListView(LoginRequiredMixin, ListView):
    model = DiagnosticConsultation
    template_name = 'diagnostics/consultation_liste.html'
    paginate_by = 25
    ordering = ('-date_diagnostic',)

    def get_queryset(self):
        qs = DiagnosticConsultation.objects.select_related('patient', 'visite')
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(
                Q(libelle__icontains=q)
                | Q(code_cim__icontains=q)
                | Q(patient__numero_patient__icontains=q)
                | Q(patient__nom__icontains=q)
            )
        type_ = self.request.GET.get('type')
        if type_:
            qs = qs.filter(type=type_)
        statut = self.request.GET.get('statut')
        if statut:
            qs = qs.filter(statut=statut)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'form_recherche': SearchForm(self.request.GET or None),
            'q': self.request.GET.get('q', ''),
            'titre': 'Diagnostics (consultation)',
            'url_create': 'diagnostics_web:diagnostic_consultation_create',
            'url_update': 'diagnostics_web:diagnostic_consultation_update',
            'url_delete': 'diagnostics_web:diagnostic_consultation_delete',
            'url_detail': 'diagnostics_web:diagnostic_consultation_detail',
            'url_import': 'diagnostics_web:diagnostic_consultation_import',
            'url_export': 'diagnostics_web:diagnostic_consultation_export',
            'breadcrumb': [('Diagnostics', reverse('diagnostics_web:accueil')),
                           ('Consultation', None)],
        })
        return ctx


class DiagnosticConsultationCreateView(LoginRequiredMixin, CreateView):
    model = DiagnosticConsultation
    form_class = DiagnosticConsultationForm
    template_name = 'diagnostics/consultation_form.html'

    def get_initial(self):
        initial = super().get_initial()
        if 'visite_pk' in self.kwargs:
            initial['visite'] = self.kwargs['visite_pk']
        return initial

    def get_success_url(self):
        messages.success(self.request, 'Diagnostic créé.')
        return reverse('diagnostics_web:diagnostic_consultation_detail',
                       kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        form.instance.id_auteur = self.request.user
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = 'Nouveau diagnostic (consultation)'
        ctx['url_retour'] = reverse('diagnostics_web:diagnostic_consultation_liste')
        return ctx


class DiagnosticConsultationUpdateView(LoginRequiredMixin, UpdateView):
    model = DiagnosticConsultation
    form_class = DiagnosticConsultationForm
    template_name = 'diagnostics/consultation_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Diagnostic modifié.')
        return reverse('diagnostics_web:diagnostic_consultation_detail',
                       kwargs={'pk': self.object.pk})


class DiagnosticConsultationDeleteView(LoginRequiredMixin, DeleteView):
    model = DiagnosticConsultation
    template_name = 'diagnostics/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, 'Diagnostic supprimé.')
        return reverse_lazy('diagnostics_web:diagnostic_consultation_liste')

    def form_valid(self, form):
        self.object.delete()
        return HttpResponseRedirect(self.get_success_url())


class DiagnosticConsultationDetailView(LoginRequiredMixin, DetailView):
    model = DiagnosticConsultation
    template_name = 'diagnostics/consultation_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = self.object.libelle
        ctx['url_retour'] = reverse('diagnostics_web:diagnostic_consultation_liste')
        return ctx


# ╔════════════════════════════════════════════════════════════╗
# ║  DIAGNOSTIC ADMISSION — CRUD                               ║
# ╚════════════════════════════════════════════════════════════╝

class DiagnosticAdmissionListView(LoginRequiredMixin, ListView):
    model = DiagnosticAdmission
    template_name = 'diagnostics/admission_liste.html'
    paginate_by = 25
    ordering = ('-date_diagnostic',)

    def get_queryset(self):
        qs = DiagnosticAdmission.objects.select_related('patient', 'admission')
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(
                Q(libelle__icontains=q)
                | Q(code_cim__icontains=q)
                | Q(patient__numero_patient__icontains=q)
                | Q(patient__nom__icontains=q)
            )
        type_ = self.request.GET.get('type')
        if type_:
            qs = qs.filter(type=type_)
        statut = self.request.GET.get('statut')
        if statut:
            qs = qs.filter(statut=statut)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'form_recherche': SearchForm(self.request.GET or None),
            'q': self.request.GET.get('q', ''),
            'titre': 'Diagnostics (admission)',
            'url_create': 'diagnostics_web:diagnostic_admission_create',
            'url_update': 'diagnostics_web:diagnostic_admission_update',
            'url_delete': 'diagnostics_web:diagnostic_admission_delete',
            'url_detail': 'diagnostics_web:diagnostic_admission_detail',
            'url_import': 'diagnostics_web:diagnostic_admission_import',
            'url_export': 'diagnostics_web:diagnostic_admission_export',
            'breadcrumb': [('Diagnostics', reverse('diagnostics_web:accueil')),
                           ('Admission', None)],
        })
        return ctx


class DiagnosticAdmissionCreateView(LoginRequiredMixin, CreateView):
    model = DiagnosticAdmission
    form_class = DiagnosticAdmissionForm
    template_name = 'diagnostics/admission_form.html'

    def get_initial(self):
        initial = super().get_initial()
        if 'admission_pk' in self.kwargs:
            initial['admission'] = self.kwargs['admission_pk']
        return initial

    def get_success_url(self):
        messages.success(self.request, 'Diagnostic créé.')
        return reverse('diagnostics_web:diagnostic_admission_detail',
                       kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        form.instance.id_auteur = self.request.user
        return super().form_valid(form)


class DiagnosticAdmissionUpdateView(LoginRequiredMixin, UpdateView):
    model = DiagnosticAdmission
    form_class = DiagnosticAdmissionForm
    template_name = 'diagnostics/admission_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Diagnostic modifié.')
        return reverse('diagnostics_web:diagnostic_admission_detail',
                       kwargs={'pk': self.object.pk})


class DiagnosticAdmissionDeleteView(LoginRequiredMixin, DeleteView):
    model = DiagnosticAdmission
    template_name = 'diagnostics/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, 'Diagnostic supprimé.')
        return reverse_lazy('diagnostics_web:diagnostic_admission_liste')

    def form_valid(self, form):
        self.object.delete()
        return HttpResponseRedirect(self.get_success_url())


class DiagnosticAdmissionDetailView(LoginRequiredMixin, DetailView):
    model = DiagnosticAdmission
    template_name = 'diagnostics/admission_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = self.object.libelle
        ctx['url_retour'] = reverse('diagnostics_web:diagnostic_admission_liste')
        return ctx


# ╔════════════════════════════════════════════════════════════╗
# ║  IMPORT / EXPORT — vues factorisées                        ║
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
                return render(request, 'diagnostics/import.html', {**ctx, 'form': form, 'rapport': rapport})
            except Exception as e:
                messages.error(request, f'Erreur : {e}')
    else:
        form = ImportFileForm()
    return render(request, 'diagnostics/import.html', {**ctx, 'form': form})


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
    return render(request, 'diagnostics/export.html', {
        'form': form,
        'titre': f'Exporter — {modele._meta.verbose_name_plural}',
        'url_retour': url_liste_name,
        'colonnes': [nom for _, nom in colonnes],
        'breadcrumb': [(modele._meta.verbose_name_plural, url_liste_name), ('Exporter', None)],
    })


@login_required
def diagnostic_consultation_import(request):
    return _vue_import(
        request, modele=DiagnosticConsultation,
        form_class=DiagnosticConsultationImportForm,
        titre='Diagnostics (consultation)',
        url_liste_name='diagnostics_web:diagnostic_consultation_liste',
        modele_label='DiagnosticConsultation',
        config_fk=FK_CONFIG['DiagnosticConsultation'],
    )


@login_required
def diagnostic_consultation_export(request):
    return _vue_export(request, modele=DiagnosticConsultation,
                       modele_label='DiagnosticConsultation',
                       prefixe='diagnostics_consultation',
                       url_liste_name='diagnostics_web:diagnostic_consultation_liste')


@login_required
def diagnostic_admission_import(request):
    return _vue_import(
        request, modele=DiagnosticAdmission,
        form_class=DiagnosticAdmissionImportForm,
        titre='Diagnostics (admission)',
        url_liste_name='diagnostics_web:diagnostic_admission_liste',
        modele_label='DiagnosticAdmission',
        config_fk=FK_CONFIG['DiagnosticAdmission'],
    )


@login_required
def diagnostic_admission_export(request):
    return _vue_export(request, modele=DiagnosticAdmission,
                       modele_label='DiagnosticAdmission',
                       prefixe='diagnostics_admission',
                       url_liste_name='diagnostics_web:diagnostic_admission_liste')


