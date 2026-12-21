"""
Vues web M12 — consultations (contexte global).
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
    ImportFileForm, ExportForm,
    SuiviPostHospitalisationForm, SuiviPostHospitalisationImportForm,
    VisiteForm, VisiteImportForm,
    FK_CONFIG, COLONNES_IMPORT_EXPORT, ORDRE_EXPORT, exemple_ligne_pour,
)
from .models import SuiviPostHospitalisation, Visite


# ╔════════════════════════════════════════════════════════════╗
# ║  ACCUEIL                                                   ║
# ╚════════════════════════════════════════════════════════════╝

@login_required
def accueil(request):
    return render(request, 'consultations/accueil.html', {
        'titre': 'Consultations',
        'breadcrumb': [('Consultations', None)],
        'stats': {
            'visites': Visite.objects.count(),
            'visites_en_cours': Visite.objects.filter(statut='en_cours').count(),
            'visites_terminees': Visite.objects.filter(statut='terminee').count(),
            'suivis': SuiviPostHospitalisation.objects.count(),
            'suivis_planifies': SuiviPostHospitalisation.objects.filter(statut='planifie').count(),
        },
    })


# ╔════════════════════════════════════════════════════════════╗
# ║  VISITE — CRUD                                             ║
# ╚════════════════════════════════════════════════════════════╝

class VisiteListView(LoginRequiredMixin, ListView):
    model = Visite
    template_name = 'consultations/visite_liste.html'
    paginate_by = 25
    ordering = ('-date', '-heure_debut')

    def get_queryset(self):
        qs = Visite.objects.select_related('patient', 'id_medecin')
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(
                Q(patient__numero_patient__icontains=q)
                | Q(patient__nom__icontains=q)
                | Q(patient__prenom__icontains=q)
                | Q(raison__icontains=q)
            )
        statut = self.request.GET.get('statut')
        if statut:
            qs = qs.filter(statut=statut)
        type_visite = self.request.GET.get('type_visite')
        if type_visite:
            qs = qs.filter(type_visite=type_visite)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'form_recherche': SearchForm(self.request.GET or None),
            'q': self.request.GET.get('q', ''),
            'statut_filtre': self.request.GET.get('statut', ''),
            'type_filtre': self.request.GET.get('type_visite', ''),
            'titre': 'Visites',
            'url_create': 'consultations_web:visite_create',
            'url_update': 'consultations_web:visite_update',
            'url_delete': 'consultations_web:visite_delete',
            'url_detail': 'consultations_web:visite_detail',
            'url_import': 'consultations_web:visite_import',
            'url_export': 'consultations_web:visite_export',
            'breadcrumb': [('Consultations', reverse('consultations_web:accueil')),
                           ('Visites', None)],
        })
        return ctx


class VisiteCreateView(LoginRequiredMixin, CreateView):
    model = Visite
    form_class = VisiteForm
    template_name = 'consultations/visite_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Visite créée.')
        return reverse('consultations_web:visite_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = 'Nouvelle visite'
        ctx['url_retour'] = reverse('consultations_web:visite_liste')
        return ctx


class VisiteUpdateView(LoginRequiredMixin, UpdateView):
    model = Visite
    form_class = VisiteForm
    template_name = 'consultations/visite_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Visite modifiée.')
        return reverse('consultations_web:visite_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = f'Modifier — {self.object}'
        ctx['url_retour'] = reverse('consultations_web:visite_detail', args=[self.object.pk])
        return ctx


class VisiteDeleteView(LoginRequiredMixin, DeleteView):
    model = Visite
    template_name = 'consultations/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, 'Visite supprimée.')
        return reverse_lazy('consultations_web:visite_liste')

    def form_valid(self, form):
        self.object.delete()
        return HttpResponseRedirect(self.get_success_url())


class VisiteDetailView(LoginRequiredMixin, DetailView):
    model = Visite
    template_name = 'consultations/visite_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = str(self.object)
        ctx['url_retour'] = reverse('consultations_web:visite_liste')
        ctx['url_update'] = 'consultations_web:visite_update'
        ctx['url_clore'] = 'consultations_web:visite_clore'
        ctx['peut_clore'] = self.object.statut == 'en_cours'
        ctx['admissions'] = self.object.admissions.order_by('-date_heure_admission')
        ctx['episodes_atu'] = self.object.episodes_atu.order_by('-date_heure_arrivee')
        ctx['diagnostics'] = self.object.diagnostics.order_by('-date_diagnostic')
        ctx['prescriptions_examens'] = self.object.prescriptions_examens.order_by('-date_heure_prescription')
        ctx['prescriptions_traitement'] = self.object.prescriptions_traitement.order_by('-date_heure')
        return ctx


@login_required
def visite_clore(request, pk):
    if request.method != 'POST':
        return redirect('consultations_web:visite_detail', pk=pk)
    visite = get_object_or_404(Visite, pk=pk)
    conclusion = request.POST.get('conclusion', '')
    decision = request.POST.get('decision', '')
    visite.clore(conclusion=conclusion, decision=decision)
    messages.success(request, 'Visite clôturée.')
    return redirect('consultations_web:visite_detail', pk=pk)


# ╔════════════════════════════════════════════════════════════╗
# ║  SUIVI POST-HOSPITALISATION — CRUD                         ║
# ╚════════════════════════════════════════════════════════════╝

class SuiviListView(LoginRequiredMixin, ListView):
    model = SuiviPostHospitalisation
    template_name = 'consultations/suivi_liste.html'
    paginate_by = 25
    ordering = ('-date_heure',)

    def get_queryset(self):
        qs = SuiviPostHospitalisation.objects.select_related('patient', 'hospitalisation')
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(
                Q(patient__numero_patient__icontains=q)
                | Q(patient__nom__icontains=q)
                | Q(motif__icontains=q)
            )
        statut = self.request.GET.get('statut')
        if statut:
            qs = qs.filter(statut=statut)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'form_recherche': SearchForm(self.request.GET or None),
            'q': self.request.GET.get('q', ''),
            'statut_filtre': self.request.GET.get('statut', ''),
            'titre': 'Suivis post-hospitalisation',
            'url_create': 'consultations_web:suivi_create',
            'url_update': 'consultations_web:suivi_update',
            'url_delete': 'consultations_web:suivi_delete',
            'url_detail': 'consultations_web:suivi_detail',
            'url_import': 'consultations_web:suivi_import',
            'url_export': 'consultations_web:suivi_export',
            'breadcrumb': [('Consultations', reverse('consultations_web:accueil')),
                           ('Suivis', None)],
        })
        return ctx


class SuiviCreateView(LoginRequiredMixin, CreateView):
    model = SuiviPostHospitalisation
    form_class = SuiviPostHospitalisationForm
    template_name = 'consultations/suivi_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Suivi créé.')
        return reverse('consultations_web:suivi_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        form.instance.id_professionnel = self.request.user
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = 'Nouveau suivi'
        ctx['url_retour'] = reverse('consultations_web:suivi_liste')
        return ctx


class SuiviUpdateView(LoginRequiredMixin, UpdateView):
    model = SuiviPostHospitalisation
    form_class = SuiviPostHospitalisationForm
    template_name = 'consultations/suivi_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Suivi modifié.')
        return reverse('consultations_web:suivi_detail', kwargs={'pk': self.object.pk})


class SuiviDeleteView(LoginRequiredMixin, DeleteView):
    model = SuiviPostHospitalisation
    template_name = 'consultations/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, 'Suivi supprimé.')
        return reverse_lazy('consultations_web:suivi_liste')

    def form_valid(self, form):
        self.object.delete()
        return HttpResponseRedirect(self.get_success_url())


class SuiviDetailView(LoginRequiredMixin, DetailView):
    model = SuiviPostHospitalisation
    template_name = 'consultations/suivi_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = str(self.object)
        ctx['url_retour'] = reverse('consultations_web:suivi_liste')
        return ctx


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
                return render(request, 'consultations/import.html', {**ctx, 'form': form, 'rapport': rapport})
            except Exception as e:
                messages.error(request, f'Erreur : {e}')
    else:
        form = ImportFileForm()
    return render(request, 'consultations/import.html', {**ctx, 'form': form})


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
    return render(request, 'consultations/export.html', {
        'form': form,
        'titre': f'Exporter — {modele._meta.verbose_name_plural}',
        'url_retour': url_liste_name,
        'colonnes': [nom for _, nom in colonnes],
        'breadcrumb': [(modele._meta.verbose_name_plural, url_liste_name), ('Exporter', None)],
    })


@login_required
def visite_import(request):
    return _vue_import(request, modele=Visite, form_class=VisiteImportForm,
                       titre='Visites', url_liste_name='consultations_web:visite_liste',
                       modele_label='Visite', config_fk=FK_CONFIG['Visite'])


@login_required
def visite_export(request):
    return _vue_export(request, modele=Visite, modele_label='Visite',
                       prefixe='visites', url_liste_name='consultations_web:visite_liste')


@login_required
def suivi_import(request):
    return _vue_import(request, modele=SuiviPostHospitalisation,
                       form_class=SuiviPostHospitalisationImportForm,
                       titre='Suivis', url_liste_name='consultations_web:suivi_liste',
                       modele_label='SuiviPostHospitalisation',
                       config_fk=FK_CONFIG['SuiviPostHospitalisation'])


@login_required
def suivi_export(request):
    return _vue_export(request, modele=SuiviPostHospitalisation,
                       modele_label='SuiviPostHospitalisation',
                       prefixe='suivis', url_liste_name='consultations_web:suivi_liste')


