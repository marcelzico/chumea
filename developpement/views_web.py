import json

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView,
)

from core.forms import SearchForm
from core.imports import (
    valider_import, executer_import, exporter_csv, exporter_xlsx, exporter_lignes,
)
from patients.models import Patient
from .models import (
    DeveloppementPsychomoteur, DeveloppementLangage, DeveloppementMotricite,
    DeveloppementPrehension, DeveloppementRelationnel,
    DeveloppementStaturoPonderal,
    TannerGarcon, TannerGarconPoilsPubiens, TannerGarconGenital,
    TannerFille, TannerFillePoilsPubiens, TannerFilleSeins, TannerFilleMenarche,
)
from .forms import (
    DeveloppementPsychomoteurForm, DeveloppementStaturoPonderalForm,
    TannerGarconForm, TannerFilleForm,
    DeveloppementPsychomoteurImportForm, DeveloppementStaturoPonderalImportForm,
    TannerGarconImportForm, TannerFilleImportForm,
    ImportFileForm, ExportForm,
    FK_CONFIG, COLONNES_IMPORT_EXPORT, ORDRE_EXPORT, exemple_ligne_pour,
    GRILLE_DPM,
)
from .constants import GRILLE_TANNER_GARCON, GRILLE_TANNER_FILLE, TRANCHES_AGE_DPM


# ===========================================================================
# Helpers JSON depuis POST
# ===========================================================================
def _extraire_reponses_dpm(request, domaine):
    """Construit {tranche: [codes cochés]} depuis POST."""
    reponses = {}
    for tranche, _label in TRANCHES_AGE_DPM:
        codes = []
        for item in GRILLE_DPM.get(domaine, {}).get(tranche, []):
            key = f'reponses_{domaine}_{tranche}_{item["code"]}'
            if request.POST.get(key) == 'on':
                codes.append(item['code'])
        if codes:
            reponses[tranche] = codes
    return reponses


def _extraire_reponses_tanner(request, prefixe, grille):
    """{stade: [codes cochés]} depuis POST pour un domaine Tanner."""
    reponses = {}
    for stade, items in grille.items():
        codes = []
        for item in items:
            key = f'reponses_{prefixe}_{stade}_{item["code"]}'
            if request.POST.get(key) == 'on':
                codes.append(item['code'])
        if codes:
            reponses[stade] = codes
    return reponses


# ===========================================================================
# Accueil
# ===========================================================================
@login_required
def accueil(request):
    return render(request, 'developpement/accueil.html', {
        'titre': 'Développement',
        'total_dpm': DeveloppementPsychomoteur.objects.count(),
        'total_staturo': DeveloppementStaturoPonderal.objects.count(),
        'total_tanner_garcon': TannerGarcon.objects.count(),
        'total_tanner_fille': TannerFille.objects.count(),
        'breadcrumb': [('Développement', None)],
    })


# ===========================================================================
# Synthèse par patient
# ===========================================================================
class PatientDeveloppementDetailView(LoginRequiredMixin, DetailView):
    model = Patient
    template_name = 'developpement/detail.html'
    context_object_name = 'patient'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': f'Développement — {self.object.nom_complet}',
            'url_retour': reverse('patients_web:patient_detail', args=[self.object.pk]),
            'dpm_list': self.object.developpements.order_by('-date_evaluation'),
            'staturo_list': self.object.mesures_croissance.order_by('-date_mesure'),
            'tanner_garcon_list': self.object.tanner_garcon.order_by('-date_evaluation'),
            'tanner_fille_list': self.object.tanner_fille.order_by('-date_evaluation'),
            'breadcrumb': [
                ('Patients', reverse('patients_web:patient_liste')),
                (self.object.nom_complet, reverse('patients_web:patient_detail', args=[self.object.pk])),
                ('Développement', None),
            ],
        })
        return ctx


# ===========================================================================
# Listes
# ===========================================================================
class DPMListView(LoginRequiredMixin, ListView):
    model = DeveloppementPsychomoteur
    template_name = 'developpement/dpm_liste.html'
    paginate_by = 25
    ordering = ('-date_evaluation', '-created_at')

    def get_queryset(self):
        qs = DeveloppementPsychomoteur.objects.select_related('patient')
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(
                Q(patient__numero_patient__icontains=q)
                | Q(patient__nom__icontains=q)
                | Q(patient__prenom__icontains=q)
            )
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'form_recherche': SearchForm(self.request.GET or None),
            'q': self.request.GET.get('q', ''),
            'titre': 'Développement psychomoteur',
            'url_create': 'developpement_web:dpm_create',
            'url_update': 'developpement_web:dpm_update',
            'url_delete': 'developpement_web:dpm_delete',
            'url_detail': 'developpement_web:dpm_detail',
            'url_import': 'developpement_web:dpm_import',
            'url_export': 'developpement_web:dpm_export',
            'breadcrumb': [('Développement', reverse('developpement_web:accueil')), ('DPM', None)],
        })
        return ctx


class StaturoListView(LoginRequiredMixin, ListView):
    model = DeveloppementStaturoPonderal
    template_name = 'developpement/staturo_liste.html'
    paginate_by = 25
    ordering = ('-date_mesure', '-created_at')

    def get_queryset(self):
        qs = DeveloppementStaturoPonderal.objects.select_related('patient')
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(
                Q(patient__numero_patient__icontains=q)
                | Q(patient__nom__icontains=q)
                | Q(patient__prenom__icontains=q)
            )
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'form_recherche': SearchForm(self.request.GET or None),
            'q': self.request.GET.get('q', ''),
            'titre': 'Développement staturo-pondéral',
            'url_create': 'developpement_web:staturo_create',
            'url_update': 'developpement_web:staturo_update',
            'url_delete': 'developpement_web:staturo_delete',
            'url_detail': 'developpement_web:staturo_detail',
            'url_import': 'developpement_web:staturo_import',
            'url_export': 'developpement_web:staturo_export',
            'breadcrumb': [('Développement', reverse('developpement_web:accueil')), ('Staturo-pondéral', None)],
        })
        return ctx


class TannerGarconListView(LoginRequiredMixin, ListView):
    model = TannerGarcon
    template_name = 'developpement/tanner_garcon_liste.html'
    paginate_by = 25
    ordering = ('-date_evaluation', '-created_at')

    def get_queryset(self):
        qs = TannerGarcon.objects.select_related('patient')
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(Q(patient__numero_patient__icontains=q) | Q(patient__nom__icontains=q) | Q(patient__prenom__icontains=q))
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'form_recherche': SearchForm(self.request.GET or None),
            'q': self.request.GET.get('q', ''),
            'titre': 'Tanner — Garçons',
            'url_create': 'developpement_web:tanner_garcon_create',
            'url_update': 'developpement_web:tanner_garcon_update',
            'url_delete': 'developpement_web:tanner_garcon_delete',
            'url_detail': 'developpement_web:tanner_garcon_detail',
            'url_import': 'developpement_web:tanner_garcon_import',
            'url_export': 'developpement_web:tanner_garcon_export',
            'breadcrumb': [('Développement', reverse('developpement_web:accueil')), ('Tanner garçons', None)],
        })
        return ctx


class TannerFilleListView(LoginRequiredMixin, ListView):
    model = TannerFille
    template_name = 'developpement/tanner_fille_liste.html'
    paginate_by = 25
    ordering = ('-date_evaluation', '-created_at')

    def get_queryset(self):
        qs = TannerFille.objects.select_related('patient')
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(Q(patient__numero_patient__icontains=q) | Q(patient__nom__icontains=q) | Q(patient__prenom__icontains=q))
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'form_recherche': SearchForm(self.request.GET or None),
            'q': self.request.GET.get('q', ''),
            'titre': 'Tanner — Filles',
            'url_create': 'developpement_web:tanner_fille_create',
            'url_update': 'developpement_web:tanner_fille_update',
            'url_delete': 'developpement_web:tanner_fille_delete',
            'url_detail': 'developpement_web:tanner_fille_detail',
            'url_import': 'developpement_web:tanner_fille_import',
            'url_export': 'developpement_web:tanner_fille_export',
            'breadcrumb': [('Développement', reverse('developpement_web:accueil')), ('Tanner filles', None)],
        })
        return ctx


# ===========================================================================
# CRUD — DPM (parent + 4 sous-domaines auto-créés)
# ===========================================================================
# Dans views_web.py

class DPMCreateView(LoginRequiredMixin, CreateView):
    model = DeveloppementPsychomoteur
    form_class = DeveloppementPsychomoteurForm
    template_name = 'developpement/dpm_form.html'

    def get_initial(self):
        initial = super().get_initial()
        patient_pk = self.request.GET.get('patient')
        if patient_pk:
            initial['patient'] = patient_pk
        return initial

    def get_success_url(self):
        messages.success(self.request, 'DPM enregistré.')
        return reverse_lazy('developpement_web:dpm_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = 'Nouvelle évaluation DPM'
        ctx['url_retour'] = reverse('developpement_web:dpm_liste')
        
        # On s'assure de ne garder que les 4 domaines attendus
        domaines_valides = ['langage', 'motricite', 'prehension', 'relationnel']
        ctx['grille_dpm'] = {k: v for k, v in GRILLE_DPM.items() if k in domaines_valides}
        
        ctx['tranches'] = TRANCHES_AGE_DPM
        ctx['reponses'] = {}
        ctx['breadcrumb'] = [
            ('Développement', reverse('developpement_web:accueil')),
            ('DPM', reverse('developpement_web:dpm_liste')),
            ('Nouveau', None),
        ]
        return ctx

    def form_valid(self, form):
        with transaction.atomic():
            self.object = form.save()
            for domaine, model in [
                ('langage', DeveloppementLangage),
                ('motricite', DeveloppementMotricite),
                ('prehension', DeveloppementPrehension),
                ('relationnel', DeveloppementRelationnel),
            ]:
                model.objects.create(dpm=self.object, reponses=_extraire_reponses_dpm(self.request, domaine))
        return redirect(self.get_success_url())


class DPMUpdateView(LoginRequiredMixin, UpdateView):
    model = DeveloppementPsychomoteur
    form_class = DeveloppementPsychomoteurForm
    template_name = 'developpement/dpm_form.html'

    def get_success_url(self):
        messages.success(self.request, 'DPM modifié.')
        return reverse_lazy('developpement_web:dpm_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        url_detail = reverse('developpement_web:dpm_detail', args=[self.object.pk])
        ctx['titre'] = f'Modifier — DPM {self.object.patient.nom_complet}'
        ctx['url_retour'] = url_detail
        ctx['grille_dpm'] = GRILLE_DPM
        ctx['tranches'] = TRANCHES_AGE_DPM
        ctx['reponses'] = {
            'langage': getattr(self.object.langage, 'reponses', {}) if hasattr(self.object, 'langage') else {},
            'motricite': getattr(self.object.motricite, 'reponses', {}) if hasattr(self.object, 'motricite') else {},
            'prehension': getattr(self.object.prehension, 'reponses', {}) if hasattr(self.object, 'prehension') else {},
            'relationnel': getattr(self.object.relationnel, 'reponses', {}) if hasattr(self.object, 'relationnel') else {},
        }
        ctx['breadcrumb'] = [
            ('Développement', reverse('developpement_web:accueil')),
            ('DPM', reverse('developpement_web:dpm_liste')),
            (self.object.patient.numero_patient, url_detail),
            ('Modifier', None),
        ]
        return ctx

    def form_valid(self, form):
        with transaction.atomic():
            self.object = form.save()
            for domaine, model in [
                ('langage', DeveloppementLangage),
                ('motricite', DeveloppementMotricite),
                ('prehension', DeveloppementPrehension),
                ('relationnel', DeveloppementRelationnel),
            ]:
                model.objects.update_or_create(
                    dpm=self.object,
                    defaults={'reponses': _extraire_reponses_dpm(self.request, domaine)},
                )
        return redirect(self.get_success_url())


class DPMDeleteView(LoginRequiredMixin, DeleteView):
    model = DeveloppementPsychomoteur
    template_name = 'developpement/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, 'DPM supprimé.')
        return reverse_lazy('developpement_web:dpm_liste')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = f'Supprimer — DPM {self.object.patient.nom_complet}'
        ctx['url_retour'] = reverse('developpement_web:dpm_liste')
        return ctx


class DPMDetailView(LoginRequiredMixin, DetailView):
    model = DeveloppementPsychomoteur
    template_name = 'developpement/dpm_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': f'DPM — {self.object.patient.nom_complet}',
            'url_retour': reverse('developpement_web:dpm_liste'),
            'url_update': 'developpement_web:dpm_update',
            'url_delete': 'developpement_web:dpm_delete',
            'grille_dpm': GRILLE_DPM,
            'tranches': TRANCHES_AGE_DPM,
            'reponses': {
                'langage': getattr(self.object.langage, 'reponses', {}) if hasattr(self.object, 'langage') else {},
                'motricite': getattr(self.object.motricite, 'reponses', {}) if hasattr(self.object, 'motricite') else {},
                'prehension': getattr(self.object.prehension, 'reponses', {}) if hasattr(self.object, 'prehension') else {},
                'relationnel': getattr(self.object.relationnel, 'reponses', {}) if hasattr(self.object, 'relationnel') else {},
            },
            'breadcrumb': [
                ('Développement', reverse('developpement_web:accueil')),
                ('DPM', reverse('developpement_web:dpm_liste')),
                (self.object.patient.numero_patient, None),
            ],
        })
        return ctx


# ===========================================================================
# CRUD — StaturoPondéral
# ===========================================================================
class StaturoCreateView(LoginRequiredMixin, CreateView):
    model = DeveloppementStaturoPonderal
    form_class = DeveloppementStaturoPonderalForm
    template_name = 'developpement/staturo_form.html'

    def get_initial(self):
        initial = super().get_initial()
        patient_pk = self.request.GET.get('patient')
        if patient_pk:
            initial['patient'] = patient_pk
        return initial

    def get_success_url(self):
        messages.success(self.request, 'Mesure enregistrée.')
        return reverse_lazy('developpement_web:staturo_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = 'Nouvelle mesure staturo-pondérale'
        ctx['url_retour'] = reverse('developpement_web:staturo_liste')
        ctx['breadcrumb'] = [
            ('Développement', reverse('developpement_web:accueil')),
            ('Staturo-pondéral', reverse('developpement_web:staturo_liste')),
            ('Nouveau', None),
        ]
        return ctx


class StaturoUpdateView(LoginRequiredMixin, UpdateView):
    model = DeveloppementStaturoPonderal
    form_class = DeveloppementStaturoPonderalForm
    template_name = 'developpement/staturo_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Mesure modifiée.')
        return reverse_lazy('developpement_web:staturo_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        url_detail = reverse('developpement_web:staturo_detail', args=[self.object.pk])
        ctx['titre'] = f'Modifier — Mesure {self.object.patient.nom_complet}'
        ctx['url_retour'] = url_detail
        ctx['breadcrumb'] = [
            ('Développement', reverse('developpement_web:accueil')),
            ('Staturo-pondéral', reverse('developpement_web:staturo_liste')),
            (self.object.patient.numero_patient, url_detail),
            ('Modifier', None),
        ]
        return ctx


class StaturoDeleteView(LoginRequiredMixin, DeleteView):
    model = DeveloppementStaturoPonderal
    template_name = 'developpement/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, 'Mesure supprimée.')
        return reverse_lazy('developpement_web:staturo_liste')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = f'Supprimer — Mesure {self.object.patient.nom_complet}'
        ctx['url_retour'] = reverse('developpement_web:staturo_liste')
        return ctx


class StaturoDetailView(LoginRequiredMixin, DetailView):
    model = DeveloppementStaturoPonderal
    template_name = 'developpement/staturo_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        # Données pour le graphique de croissance
        mesures = (
            DeveloppementStaturoPonderal.objects
            .filter(patient=self.object.patient)
            .order_by('date_mesure')
        )
        ctx.update({
            'titre': f'Staturo-pondéral — {self.object.patient.nom_complet}',
            'url_retour': reverse('developpement_web:staturo_liste'),
            'url_update': 'developpement_web:staturo_update',
            'url_delete': 'developpement_web:staturo_delete',
            'mesures_chart': [
                {
                    'date': m.date_mesure.isoformat(),
                    'poids': float(m.poids) if m.poids else None,
                    'taille': float(m.taille) if m.taille else None,
                    'imc': m.imc,
                }
                for m in mesures
            ],
            'breadcrumb': [
                ('Développement', reverse('developpement_web:accueil')),
                ('Staturo-pondéral', reverse('developpement_web:staturo_liste')),
                (self.object.patient.numero_patient, None),
            ],
        })
        return ctx


# ===========================================================================
# CRUD — Tanner Garçon (parent + 2 sous-domaines auto-créés)
# ===========================================================================
class TannerGarconCreateView(LoginRequiredMixin, CreateView):
    model = TannerGarcon
    form_class = TannerGarconForm
    template_name = 'developpement/tanner_garcon_form.html'

    def get_initial(self):
        initial = super().get_initial()
        patient_pk = self.request.GET.get('patient')
        if patient_pk:
            initial['patient'] = patient_pk
        return initial

    def get_success_url(self):
        messages.success(self.request, 'Évaluation Tanner garçon enregistrée.')
        return reverse_lazy('developpement_web:tanner_garcon_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = 'Nouvelle évaluation Tanner — Garçon'
        ctx['url_retour'] = reverse('developpement_web:tanner_garcon_liste')
        ctx['grille'] = GRILLE_TANNER_GARCON
        ctx['reponses'] = {}
        ctx['breadcrumb'] = [
            ('Développement', reverse('developpement_web:accueil')),
            ('Tanner garçons', reverse('developpement_web:tanner_garcon_liste')),
            ('Nouveau', None),
        ]
        return ctx

    def form_valid(self, form):
        with transaction.atomic():
            self.object = form.save()
            TannerGarconPoilsPubiens.objects.create(
                tanner=self.object,
                reponses=_extraire_reponses_tanner(self.request, 'poils_pubiens', GRILLE_TANNER_GARCON['poils_pubiens']),
            )
            TannerGarconGenital.objects.create(
                tanner=self.object,
                reponses=_extraire_reponses_tanner(self.request, 'genital', GRILLE_TANNER_GARCON['genital']),
            )
        return redirect(self.get_success_url())


class TannerGarconUpdateView(LoginRequiredMixin, UpdateView):
    model = TannerGarcon
    form_class = TannerGarconForm
    template_name = 'developpement/tanner_garcon_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Évaluation Tanner garçon modifiée.')
        return reverse_lazy('developpement_web:tanner_garcon_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        url_detail = reverse('developpement_web:tanner_garcon_detail', args=[self.object.pk])
        ctx['titre'] = f'Modifier — Tanner garçon {self.object.patient.nom_complet}'
        ctx['url_retour'] = url_detail
        ctx['grille'] = GRILLE_TANNER_GARCON
        ctx['reponses'] = {
            'poils_pubiens': getattr(self.object.poils_pubiens, 'reponses', {}) if hasattr(self.object, 'poils_pubiens') else {},
            'genital': getattr(self.object.genital, 'reponses', {}) if hasattr(self.object, 'genital') else {},
        }
        ctx['breadcrumb'] = [
            ('Développement', reverse('developpement_web:accueil')),
            ('Tanner garçons', reverse('developpement_web:tanner_garcon_liste')),
            (self.object.patient.numero_patient, url_detail),
            ('Modifier', None),
        ]
        return ctx

    def form_valid(self, form):
        with transaction.atomic():
            self.object = form.save()
            TannerGarconPoilsPubiens.objects.update_or_create(
                tanner=self.object,
                defaults={'reponses': _extraire_reponses_tanner(self.request, 'poils_pubiens', GRILLE_TANNER_GARCON['poils_pubiens'])},
            )
            TannerGarconGenital.objects.update_or_create(
                tanner=self.object,
                defaults={'reponses': _extraire_reponses_tanner(self.request, 'genital', GRILLE_TANNER_GARCON['genital'])},
            )
        return redirect(self.get_success_url())


class TannerGarconDeleteView(LoginRequiredMixin, DeleteView):
    model = TannerGarcon
    template_name = 'developpement/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, 'Évaluation Tanner garçon supprimée.')
        return reverse_lazy('developpement_web:tanner_garcon_liste')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = f'Supprimer — Tanner garçon {self.object.patient.nom_complet}'
        ctx['url_retour'] = reverse('developpement_web:tanner_garcon_liste')
        return ctx


class TannerGarconDetailView(LoginRequiredMixin, DetailView):
    model = TannerGarcon
    template_name = 'developpement/tanner_garcon_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': f'Tanner garçon — {self.object.patient.nom_complet}',
            'url_retour': reverse('developpement_web:tanner_garcon_liste'),
            'url_update': 'developpement_web:tanner_garcon_update',
            'url_delete': 'developpement_web:tanner_garcon_delete',
            'grille': GRILLE_TANNER_GARCON,
            'reponses': {
                'poils_pubiens': getattr(self.object.poils_pubiens, 'reponses', {}) if hasattr(self.object, 'poils_pubiens') else {},
                'genital': getattr(self.object.genital, 'reponses', {}) if hasattr(self.object, 'genital') else {},
            },
            'breadcrumb': [
                ('Développement', reverse('developpement_web:accueil')),
                ('Tanner garçons', reverse('developpement_web:tanner_garcon_liste')),
                (self.object.patient.numero_patient, None),
            ],
        })
        return ctx


# ===========================================================================
# CRUD — Tanner Fille (parent + 3 sous-domaines auto-créés)
# ===========================================================================
class TannerFilleCreateView(LoginRequiredMixin, CreateView):
    model = TannerFille
    form_class = TannerFilleForm
    template_name = 'developpement/tanner_fille_form.html'

    def get_initial(self):
        initial = super().get_initial()
        patient_pk = self.request.GET.get('patient')
        if patient_pk:
            initial['patient'] = patient_pk
        return initial

    def get_success_url(self):
        messages.success(self.request, 'Évaluation Tanner fille enregistrée.')
        return reverse_lazy('developpement_web:tanner_fille_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = 'Nouvelle évaluation Tanner — Fille'
        ctx['url_retour'] = reverse('developpement_web:tanner_fille_liste')
        ctx['grille'] = GRILLE_TANNER_FILLE
        ctx['reponses'] = {}
        ctx['breadcrumb'] = [
            ('Développement', reverse('developpement_web:accueil')),
            ('Tanner filles', reverse('developpement_web:tanner_fille_liste')),
            ('Nouveau', None),
        ]
        return ctx

    def form_valid(self, form):
        with transaction.atomic():
            self.object = form.save()
            TannerFillePoilsPubiens.objects.create(
                tanner=self.object,
                reponses=_extraire_reponses_tanner(self.request, 'poils_pubiens', GRILLE_TANNER_FILLE['poils_pubiens']),
            )
            TannerFilleSeins.objects.create(
                tanner=self.object,
                reponses=_extraire_reponses_tanner(self.request, 'seins', GRILLE_TANNER_FILLE['seins']),
            )
            menarche_val = self.request.POST.get('menarche', 'non')
            date_men = self.request.POST.get('date_menarche') or None
            TannerFilleMenarche.objects.create(
                tanner=self.object, menarche=menarche_val, date_menarche=date_men,
            )
        return redirect(self.get_success_url())


class TannerFilleUpdateView(LoginRequiredMixin, UpdateView):
    model = TannerFille
    form_class = TannerFilleForm
    template_name = 'developpement/tanner_fille_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Évaluation Tanner fille modifiée.')
        return reverse_lazy('developpement_web:tanner_fille_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        url_detail = reverse('developpement_web:tanner_fille_detail', args=[self.object.pk])
        ctx['titre'] = f'Modifier — Tanner fille {self.object.patient.nom_complet}'
        ctx['url_retour'] = url_detail
        ctx['grille'] = GRILLE_TANNER_FILLE
        ctx['reponses'] = {
            'poils_pubiens': getattr(self.object.poils_pubiens, 'reponses', {}) if hasattr(self.object, 'poils_pubiens') else {},
            'seins': getattr(self.object.seins, 'reponses', {}) if hasattr(self.object, 'seins') else {},
        }
        ctx['menarche'] = getattr(self.object, 'menarche', None)
        ctx['breadcrumb'] = [
            ('Développement', reverse('developpement_web:accueil')),
            ('Tanner filles', reverse('developpement_web:tanner_fille_liste')),
            (self.object.patient.numero_patient, url_detail),
            ('Modifier', None),
        ]
        return ctx

    def form_valid(self, form):
        with transaction.atomic():
            self.object = form.save()
            TannerFillePoilsPubiens.objects.update_or_create(
                tanner=self.object,
                defaults={'reponses': _extraire_reponses_tanner(self.request, 'poils_pubiens', GRILLE_TANNER_FILLE['poils_pubiens'])},
            )
            TannerFilleSeins.objects.update_or_create(
                tanner=self.object,
                defaults={'reponses': _extraire_reponses_tanner(self.request, 'seins', GRILLE_TANNER_FILLE['seins'])},
            )
            TannerFilleMenarche.objects.update_or_create(
                tanner=self.object,
                defaults={
                    'menarche': self.request.POST.get('menarche', 'non'),
                    'date_menarche': self.request.POST.get('date_menarche') or None,
                },
            )
        return redirect(self.get_success_url())


class TannerFilleDeleteView(LoginRequiredMixin, DeleteView):
    model = TannerFille
    template_name = 'developpement/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, 'Évaluation Tanner fille supprimée.')
        return reverse_lazy('developpement_web:tanner_fille_liste')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = f'Supprimer — Tanner fille {self.object.patient.nom_complet}'
        ctx['url_retour'] = reverse('developpement_web:tanner_fille_liste')
        return ctx


class TannerFilleDetailView(LoginRequiredMixin, DetailView):
    model = TannerFille
    template_name = 'developpement/tanner_fille_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': f'Tanner fille — {self.object.patient.nom_complet}',
            'url_retour': reverse('developpement_web:tanner_fille_liste'),
            'url_update': 'developpement_web:tanner_fille_update',
            'url_delete': 'developpement_web:tanner_fille_delete',
            'grille': GRILLE_TANNER_FILLE,
            'reponses': {
                'poils_pubiens': getattr(self.object.poils_pubiens, 'reponses', {}) if hasattr(self.object, 'poils_pubiens') else {},
                'seins': getattr(self.object.seins, 'reponses', {}) if hasattr(self.object, 'seins') else {},
            },
            'menarche': getattr(self.object, 'menarche', None),
            'breadcrumb': [
                ('Développement', reverse('developpement_web:accueil')),
                ('Tanner filles', reverse('developpement_web:tanner_fille_liste')),
                (self.object.patient.numero_patient, None),
            ],
        })
        return ctx


# ===========================================================================
# Import / Export (helpers)
# ===========================================================================
def _vue_import(request, *, modele, form_class, titre, url_liste_name,
                modele_label, config_fk=None, fallbacks=None):
    colonnes = COLONNES_IMPORT_EXPORT[modele_label]
    colonnes_exemple = [nom for _, nom in colonnes]
    exemple_ligne = exemple_ligne_pour(modele_label)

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
                return render(request, 'developpement/import.html', {
                    'form': form, 'rapport': rapport, 'titre': titre,
                    'url_retour': reverse(url_liste_name),
                    'colonnes_exemple': colonnes_exemple, 'exemple_ligne': exemple_ligne,
                    'breadcrumb': [(titre, reverse(url_liste_name)), ('Importer', None)],
                })
            except Exception as e:
                messages.error(request, f'Erreur : {e}')
    else:
        form = ImportFileForm()
    return render(request, 'developpement/import.html', {
        'form': form, 'titre': titre, 'url_retour': reverse(url_liste_name),
        'colonnes_exemple': colonnes_exemple, 'exemple_ligne': exemple_ligne,
        'breadcrumb': [(titre, reverse(url_liste_name)), ('Importer', None)],
    })


def _vue_export(request, *, modele, modele_label, prefixe, url_liste_name):
    colonnes = COLONNES_IMPORT_EXPORT[modele_label]
    if request.method == 'POST':
        form = ExportForm(request.POST)
        if form.is_valid():
            fmt = form.cleaned_data['format']
            qs = modele.objects.all().order_by(*ORDRE_EXPORT.get(modele_label, ('-created_at',)))
            lignes = exporter_lignes(qs, colonnes)
            noms_colonnes = [nom for _, nom in colonnes]
            if fmt == 'csv':
                contenu = exporter_csv(lignes, noms_colonnes)
                resp = HttpResponse(contenu, content_type='text/csv; charset=utf-8-sig')
                resp['Content-Disposition'] = f'attachment; filename="{prefixe}.csv"'
            else:
                contenu = exporter_xlsx(lignes, noms_colonnes)
                resp = HttpResponse(contenu, content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
                resp['Content-Disposition'] = f'attachment; filename="{prefixe}.xlsx"'
            return resp
    else:
        form = ExportForm()
    return render(request, 'developpement/export.html', {
        'form': form, 'titre': f'Exporter — {modele._meta.verbose_name_plural}',
        'url_retour': reverse(url_liste_name),
        'colonnes': [nom for _, nom in colonnes],
        'breadcrumb': [(modele._meta.verbose_name_plural, reverse(url_liste_name)), ('Exporter', None)],
    })


@login_required
def dpm_import(request):
    return _vue_import(request, modele=DeveloppementPsychomoteur, form_class=DeveloppementPsychomoteurImportForm,
                       titre='DPM', url_liste_name='developpement_web:dpm_liste', modele_label='DeveloppementPsychomoteur',
                       config_fk=FK_CONFIG['DeveloppementPsychomoteur'])


@login_required
def dpm_export(request):
    return _vue_export(request, modele=DeveloppementPsychomoteur, modele_label='DeveloppementPsychomoteur',
                       prefixe='dpm', url_liste_name='developpement_web:dpm_liste')


@login_required
def staturo_import(request):
    return _vue_import(request, modele=DeveloppementStaturoPonderal, form_class=DeveloppementStaturoPonderalImportForm,
                       titre='Staturo-pondéral', url_liste_name='developpement_web:staturo_liste',
                       modele_label='DeveloppementStaturoPonderal', config_fk=FK_CONFIG['DeveloppementStaturoPonderal'])


@login_required
def staturo_export(request):
    return _vue_export(request, modele=DeveloppementStaturoPonderal, modele_label='DeveloppementStaturoPonderal',
                       prefixe='staturo', url_liste_name='developpement_web:staturo_liste')


@login_required
def tanner_garcon_import(request):
    return _vue_import(request, modele=TannerGarcon, form_class=TannerGarconImportForm,
                       titre='Tanner garçons', url_liste_name='developpement_web:tanner_garcon_liste',
                       modele_label='TannerGarcon', config_fk=FK_CONFIG['TannerGarcon'])


@login_required
def tanner_garcon_export(request):
    return _vue_export(request, modele=TannerGarcon, modele_label='TannerGarcon',
                       prefixe='tanner_garcons', url_liste_name='developpement_web:tanner_garcon_liste')


@login_required
def tanner_fille_import(request):
    return _vue_import(request, modele=TannerFille, form_class=TannerFilleImportForm,
                       titre='Tanner filles', url_liste_name='developpement_web:tanner_fille_liste',
                       modele_label='TannerFille', config_fk=FK_CONFIG['TannerFille'])


@login_required
def tanner_fille_export(request):
    return _vue_export(request, modele=TannerFille, modele_label='TannerFille',
                       prefixe='tanner_filles', url_liste_name='developpement_web:tanner_fille_liste')


