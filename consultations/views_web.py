"""
Vues web M12 consultations.

Reproduit le pattern patients/views_web.py :
- accueil
- ListView / CreateView / UpdateView / DeleteView pour Visite et Suivi
- Détail Visite et Suivi
- _vue_import / _vue_export recopiées localement (convention socle :
  ne pas toucher core)
- wrappers import/export par modèle
"""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render
from django.urls import reverse, reverse_lazy
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView,
)

from core.forms import SearchForm
from core.imports import (
    valider_import, executer_import,
    exporter_csv, exporter_xlsx, exporter_lignes,
)

from .models import Visite, SuiviPostHospitalisation
from .forms import (
    VisiteForm, SuiviPostHospitalisationForm,
    VisiteImportForm, SuiviPostHospitalisationImportForm,
    ImportFileForm, ExportForm,
    FK_CONFIG, COLONNES_IMPORT_EXPORT, ORDRE_EXPORT, exemple_ligne_pour,
)


# ===========================================================================
# Accueil
# ===========================================================================
@login_required
def accueil(request):
    return render(request, 'consultations/accueil.html', {
        'total_visites': Visite.objects.count(),
        'total_visites_en_cours': Visite.objects.filter(statut='en_cours').count(),
        'total_suivis': SuiviPostHospitalisation.objects.count(),
        'total_suivis_planifies': SuiviPostHospitalisation.objects.filter(statut='planifie').count(),
        'titre': 'Consultations (M12)',
        'breadcrumb': [('Consultations', None)],
    })


# ===========================================================================
# Visite — CRUD
# ===========================================================================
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
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'form_recherche': SearchForm(self.request.GET or None),
            'q': self.request.GET.get('q', ''),
            'titre': 'Visites',
            'url_create': 'consultations_web:visite_create',
            'url_update': 'consultations_web:visite_update',
            'url_delete': 'consultations_web:visite_delete',
            'url_detail': 'consultations_web:visite_detail',
            'url_import': 'consultations_web:visite_import',
            'url_export': 'consultations_web:visite_export',
            'breadcrumb': [('Visites', None)],
        })
        return ctx


class VisiteCreateView(LoginRequiredMixin, CreateView):
    model = Visite
    form_class = VisiteForm
    template_name = 'consultations/visite_form.html'

    def get_success_url(self):
        messages.success(self.request, f'Visite du {self.object.date} créée.')
        return reverse_lazy('consultations_web:visite_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = 'Nouvelle visite'
        ctx['url_retour'] = reverse('consultations_web:visite_liste')
        ctx['breadcrumb'] = [
            ('Visites', reverse('consultations_web:visite_liste')),
            ('Nouvelle', None),
        ]
        return ctx

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Visite créée.')
        return response


class VisiteUpdateView(LoginRequiredMixin, UpdateView):
    model = Visite
    form_class = VisiteForm
    template_name = 'consultations/visite_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Visite modifiée.')
        return reverse_lazy('consultations_web:visite_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        url_detail = reverse('consultations_web:visite_detail', args=[self.object.pk])
        ctx['titre'] = f'Modifier — Visite du {self.object.date}'
        ctx['url_retour'] = url_detail
        ctx['breadcrumb'] = [
            ('Visites', reverse('consultations_web:visite_liste')),
            (f'Visite du {self.object.date}', url_detail),
            ('Modifier', None),
        ]
        return ctx


class VisiteDeleteView(LoginRequiredMixin, DeleteView):
    model = Visite
    template_name = 'consultations/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, 'Visite supprimée.')
        return reverse_lazy('consultations_web:visite_liste')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = f'Supprimer — Visite du {self.object.date}'
        ctx['url_retour'] = reverse('consultations_web:visite_liste')
        return ctx


class VisiteDetailView(LoginRequiredMixin, DetailView):
    model = Visite
    template_name = 'consultations/visite_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': f'Visite du {self.object.date}',
            'url_retour': reverse('consultations_web:visite_liste'),
            'url_update': 'consultations_web:visite_update',
            'url_delete': 'consultations_web:visite_delete',
            'breadcrumb': [
                ('Visites', reverse('consultations_web:visite_liste')),
                (f'Visite du {self.object.date}', None),
            ],
        })
        return ctx


# ===========================================================================
# Suivi post-hospitalisation — CRUD
# ===========================================================================
class SuiviListView(LoginRequiredMixin, ListView):
    model = SuiviPostHospitalisation
    template_name = 'consultations/suivi_liste.html'
    paginate_by = 25
    ordering = ('-date_heure',)

    def get_queryset(self):
        qs = SuiviPostHospitalisation.objects.select_related('patient', 'id_professionnel', 'hospitalisation')
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(
                Q(patient__numero_patient__icontains=q)
                | Q(patient__nom__icontains=q)
                | Q(patient__prenom__icontains=q)
                | Q(motif__icontains=q)
            )
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'form_recherche': SearchForm(self.request.GET or None),
            'q': self.request.GET.get('q', ''),
            'titre': 'Suivis post-hospitalisation',
            'url_create': 'consultations_web:suivi_create',
            'url_update': 'consultations_web:suivi_update',
            'url_delete': 'consultations_web:suivi_delete',
            'url_detail': 'consultations_web:suivi_detail',
            'url_import': 'consultations_web:suivi_import',
            'url_export': 'consultations_web:suivi_export',
            'breadcrumb': [('Suivis', None)],
        })
        return ctx


class SuiviCreateView(LoginRequiredMixin, CreateView):
    model = SuiviPostHospitalisation
    form_class = SuiviPostHospitalisationForm
    template_name = 'consultations/suivi_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Suivi créé.')
        return reverse_lazy('consultations_web:suivi_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = 'Nouveau suivi'
        ctx['url_retour'] = reverse('consultations_web:suivi_liste')
        ctx['breadcrumb'] = [
            ('Suivis', reverse('consultations_web:suivi_liste')),
            ('Nouveau', None),
        ]
        return ctx


class SuiviUpdateView(LoginRequiredMixin, UpdateView):
    model = SuiviPostHospitalisation
    form_class = SuiviPostHospitalisationForm
    template_name = 'consultations/suivi_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Suivi modifié.')
        return reverse_lazy('consultations_web:suivi_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        url_detail = reverse('consultations_web:suivi_detail', args=[self.object.pk])
        ctx['titre'] = f'Modifier — Suivi du {self.object.date_heure:%Y-%m-%d}'
        ctx['url_retour'] = url_detail
        ctx['breadcrumb'] = [
            ('Suivis', reverse('consultations_web:suivi_liste')),
            (f'Suivi du {self.object.date_heure:%Y-%m-%d}', url_detail),
            ('Modifier', None),
        ]
        return ctx


class SuiviDeleteView(LoginRequiredMixin, DeleteView):
    model = SuiviPostHospitalisation
    template_name = 'consultations/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, 'Suivi supprimé.')
        return reverse_lazy('consultations_web:suivi_liste')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = f'Supprimer — Suivi du {self.object.date_heure:%Y-%m-%d}'
        ctx['url_retour'] = reverse('consultations_web:suivi_liste')
        return ctx


class SuiviDetailView(LoginRequiredMixin, DetailView):
    model = SuiviPostHospitalisation
    template_name = 'consultations/suivi_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': f'Suivi du {self.object.date_heure:%Y-%m-%d}',
            'url_retour': reverse('consultations_web:suivi_liste'),
            'url_update': 'consultations_web:suivi_update',
            'url_delete': 'consultations_web:suivi_delete',
            'breadcrumb': [
                ('Suivis', reverse('consultations_web:suivi_liste')),
                (f'Suivi du {self.object.date_heure:%Y-%m-%d}', None),
            ],
        })
        return ctx


# ===========================================================================
# Import / Export — recopiées localement (ne pas toucher core)
# ===========================================================================
def _vue_import(request, *, modele, form_class, titre, url_liste_name,
                modele_label, config_fk=None, fallbacks=None):
    colonnes = COLONNES_IMPORT_EXPORT[modele_label]
    colonnes_exemple = [nom for _, nom in colonnes]
    exemple_ligne = exemple_ligne_pour(modele_label)
    url_liste = reverse(url_liste_name)

    if request.method == 'POST':
        form = ImportFileForm(request.POST, request.FILES)
        if form.is_valid():
            fichier = form.cleaned_data['fichier']
            mode = form.cleaned_data['mode']
            try:
                if mode == 'valider':
                    rapport = valider_import(fichier, form_class, config_fk=config_fk, fallbacks=fallbacks)
                else:
                    rapport = executer_import(fichier, form_class, config_fk=config_fk, fallbacks=fallbacks)
                    if rapport.tous_valides:
                        messages.success(request, f'{rapport.nb_valides} ligne(s) importée(s).')
                    else:
                        messages.warning(request, f'{rapport.nb_valides} importée(s), {rapport.nb_invalides} en erreur.')
                return render(request, 'consultations/import.html', {
                    'form': form, 'rapport': rapport, 'titre': titre,
                    'url_retour': url_liste,
                    'colonnes_exemple': colonnes_exemple,
                    'exemple_ligne': exemple_ligne,
                    'breadcrumb': [(titre, url_liste), ('Importer', None)],
                })
            except Exception as e:
                messages.error(request, f'Erreur lors de la lecture du fichier : {e}')
    else:
        form = ImportFileForm()

    return render(request, 'consultations/import.html', {
        'form': form, 'titre': titre, 'url_retour': url_liste,
        'colonnes_exemple': colonnes_exemple, 'exemple_ligne': exemple_ligne,
        'breadcrumb': [(titre, url_liste), ('Importer', None)],
    })


def _vue_export(request, *, modele, modele_label, prefixe, url_liste_name):
    colonnes = COLONNES_IMPORT_EXPORT[modele_label]
    url_liste = reverse(url_liste_name)
    if request.method == 'POST':
        form = ExportForm(request.POST)
        if form.is_valid():
            fmt = form.cleaned_data['format']
            qs = modele.objects.all()
            ordre = ORDRE_EXPORT.get(modele_label)
            if ordre:
                qs = qs.order_by(*ordre)
            lignes = exporter_lignes(qs, colonnes)
            noms_colonnes = [nom for _, nom in colonnes]
            if fmt == 'csv':
                contenu = exporter_csv(lignes, noms_colonnes)
                resp = HttpResponse(contenu, content_type='text/csv; charset=utf-8-sig')
                resp['Content-Disposition'] = f'attachment; filename="{prefixe}.csv"'
            else:
                contenu = exporter_xlsx(lignes, noms_colonnes)
                resp = HttpResponse(
                    contenu,
                    content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                )
                resp['Content-Disposition'] = f'attachment; filename="{prefixe}.xlsx"'
            return resp
    else:
        form = ExportForm()
    return render(request, 'consultations/export.html', {
        'form': form, 'titre': f'Exporter — {modele._meta.verbose_name_plural}',
        'url_retour': url_liste,
        'colonnes': [nom for _, nom in colonnes],
        'breadcrumb': [(modele._meta.verbose_name_plural, url_liste), ('Exporter', None)],
    })


@login_required
def visite_import(request):
    return _vue_import(
        request, modele=Visite, form_class=VisiteImportForm, titre='Visites',
        url_liste_name='consultations_web:visite_liste', modele_label='Visite',
        config_fk=FK_CONFIG['Visite'],
    )


@login_required
def visite_export(request):
    return _vue_export(request, modele=Visite, modele_label='Visite',
                       prefixe='visites', url_liste_name='consultations_web:visite_liste')


@login_required
def suivi_import(request):
    return _vue_import(
        request, modele=SuiviPostHospitalisation,
        form_class=SuiviPostHospitalisationImportForm, titre='Suivis',
        url_liste_name='consultations_web:suivi_liste',
        modele_label='SuiviPostHospitalisation',
        config_fk=FK_CONFIG['SuiviPostHospitalisation'],
    )


@login_required
def suivi_export(request):
    return _vue_export(request, modele=SuiviPostHospitalisation,
                       modele_label='SuiviPostHospitalisation',
                       prefixe='suivis', url_liste_name='consultations_web:suivi_liste')
    
    