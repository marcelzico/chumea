"""
Vues web M10 — parcours (version remaniée).
Pattern identique à patients/views_web.py (import/export factorisés, URL résolues).
"""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse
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
    AdmissionForm, AdmissionImportForm,
    COLONNES_IMPORT_EXPORT, DecesForm, DecesImportForm,
    EpisodeATUForm, EpisodeATUImportForm, ExportForm, FK_CONFIG,
    HospitalisationForm, HospitalisationImportForm,
    ImportFileForm, LitForm, LitImportForm,
    MouvementPatientForm, ORDRE_EXPORT, SortieForm, SortieImportForm,
    UniteForm, UniteImportForm, exemple_ligne_pour,
)
from .models import (
    Admission, Deces, EpisodeATU, Hospitalisation,
    Lit, MouvementPatient, Sortie, Unite,
)


# ╔════════════════════════════════════════════════════════════╗
# ║  ACCUEIL                                                   ║
# ╚════════════════════════════════════════════════════════════╝

@login_required
def accueil(request):
    return render(request, 'parcours/accueil.html', {
        'titre': 'Parcours patient',
        'breadcrumb': [('Parcours', None)],
        'stats': {
            'episodes_atu': EpisodeATU.objects.count(),
            'episodes_atu_ouverts': EpisodeATU.objects.filter(statut_episode='en_cours').count(),
            'admissions': Admission.objects.count(),
            'admissions_validees': Admission.objects.filter(statut='valide').count(),
            'hospitalisations_actives': Hospitalisation.objects.filter(
                date_heure_sortie__isnull=True
            ).count(),
            'lits_total': Lit.objects.count(),
            'lits_disponibles': Lit.objects.filter(
                hospitalisations__date_heure_sortie__isnull=True
            ).distinct().count(),
            'sorties': Sortie.objects.count(),
            'deces': Deces.objects.count(),
        },
    })


# ╔════════════════════════════════════════════════════════════╗
# ║  EPISODE ATU — CRUD                                        ║
# ╚════════════════════════════════════════════════════════════╝

class EpisodeATUListView(LoginRequiredMixin, ListView):
    model = EpisodeATU
    template_name = 'parcours/atu_liste.html'
    paginate_by = 25
    ordering = ('-date_heure_arrivee',)

    def get_queryset(self):
        qs = EpisodeATU.objects.select_related('visite__patient')
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(
                Q(visite__patient__numero_patient__icontains=q)
                | Q(visite__patient__nom__icontains=q)
                | Q(visite__patient__prenom__icontains=q)
                | Q(raison__icontains=q)
            )
        statut = self.request.GET.get('statut')
        if statut:
            qs = qs.filter(statut_episode=statut)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'form_recherche': SearchForm(self.request.GET or None),
            'q': self.request.GET.get('q', ''),
            'statut_filtre': self.request.GET.get('statut', ''),
            'titre': 'Épisodes ATU',
            'url_create': 'parcours_web:atu_create',
            'url_update': 'parcours_web:atu_update',
            'url_delete': 'parcours_web:atu_delete',
            'url_detail': 'parcours_web:atu_detail',
            'url_import': 'parcours_web:atu_import',
            'url_export': 'parcours_web:atu_export',
            'breadcrumb': [('Parcours', reverse('parcours_web:accueil')),
                           ('ATU', None)],
        })
        return ctx


class EpisodeATUCreateView(LoginRequiredMixin, CreateView):
    model = EpisodeATU
    form_class = EpisodeATUForm
    template_name = 'parcours/atu_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Épisode ATU créé.')
        return reverse_lazy('parcours_web:atu_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = 'Nouvel épisode ATU'
        ctx['url_retour'] = reverse('parcours_web:atu_liste')
        ctx['breadcrumb'] = [('ATU', reverse('parcours_web:atu_liste')), ('Nouveau', None)]
        return ctx

    def form_valid(self, form):
        form.instance.cree_par = self.request.user
        return super().form_valid(form)


class EpisodeATUUpdateView(LoginRequiredMixin, UpdateView):
    model = EpisodeATU
    form_class = EpisodeATUForm
    template_name = 'parcours/atu_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Épisode ATU modifié.')
        return reverse_lazy('parcours_web:atu_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        url_detail = reverse('parcours_web:atu_detail', args=[self.object.pk])
        ctx['titre'] = f'Modifier — ATU {self.object}'
        ctx['url_retour'] = url_detail
        ctx['breadcrumb'] = [
            ('ATU', reverse('parcours_web:atu_liste')),
            (str(self.object), url_detail),
            ('Modifier', None),
        ]
        return ctx


class EpisodeATUDeleteView(LoginRequiredMixin, DeleteView):
    model = EpisodeATU
    template_name = 'parcours/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, 'Épisode ATU supprimé.')
        return reverse_lazy('parcours_web:atu_liste')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = f'Supprimer — ATU {self.object}'
        ctx['url_retour'] = reverse('parcours_web:atu_liste')
        return ctx

    def form_valid(self, form):
        self.object.delete()
        return HttpResponseRedirect(self.get_success_url())


class EpisodeATUDetailView(LoginRequiredMixin, DetailView):
    model = EpisodeATU
    template_name = 'parcours/atu_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': f"ATU — {self.object}",
            'url_retour': reverse('parcours_web:atu_liste'),
            'url_update': 'parcours_web:atu_update',
            'url_delete': 'parcours_web:atu_delete',
            'admissions': self.object.admissions.order_by('-date_heure_admission'),
            'deces': self.object.deces.order_by('-date_heure_deces'),
            'peut_clore': self.object.statut_episode == 'en_cours',
            'url_clore': 'parcours_web:atu_clore',
            'url_admission_create': 'parcours_web:admission_create',
            'url_deces_create': 'parcours_web:deces_create',
            'url_audio_upload': 'parcours_web:atu_audio_upload',
        })
        return ctx


@login_required
def atu_clore(request, pk):
    """POST — clôt un épisode ATU."""
    if request.method != 'POST':
        return redirect('parcours_web:atu_detail', pk=pk)
    episode = get_object_or_404(EpisodeATU, pk=pk)
    episode.clore()
    messages.success(request, 'Épisode ATU clôturé.')
    return redirect('parcours_web:atu_detail', pk=pk)


@login_required
def atu_audio_upload(request, pk):
    """POST — upload d'un enregistrement audio (JS MediaRecorder) sur un épisode ATU."""
    if request.method != 'POST':
        return JsonResponse({'error': 'POST requis'}, status=405)
    episode = get_object_or_404(EpisodeATU, pk=pk)
    fichier = request.FILES.get('audio')
    if not fichier:
        return JsonResponse({'error': 'Fichier audio manquant'}, status=400)
    # Validation simple (taille max 50 Mo)
    if fichier.size > 50 * 1024 * 1024:
        return JsonResponse({'error': 'Fichier trop volumineux (50 Mo max)'}, status=400)
    episode.enregistrement = fichier
    episode.save(update_fields=['enregistrement', 'updated_at'])
    return JsonResponse({'status': 'ok', 'url': episode.enregistrement.url})


# ╔════════════════════════════════════════════════════════════╗
# ║  ADMISSION — CRUD                                          ║
# ╚════════════════════════════════════════════════════════════╝

class AdmissionListView(LoginRequiredMixin, ListView):
    model = Admission
    template_name = 'parcours/admission_liste.html'
    paginate_by = 25
    ordering = ('-date_heure_admission',)

    def get_queryset(self):
        qs = Admission.objects.select_related('patient', 'service')
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(
                Q(numero_admission__icontains=q)
                | Q(patient__numero_patient__icontains=q)
                | Q(patient__nom__icontains=q)
                | Q(patient__prenom__icontains=q)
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
            'titre': 'Admissions',
            'url_create': 'parcours_web:admission_create',
            'url_update': 'parcours_web:admission_update',
            'url_delete': 'parcours_web:admission_delete',
            'url_detail': 'parcours_web:admission_detail',
            'url_import': 'parcours_web:admission_import',
            'url_export': 'parcours_web:admission_export',
            'breadcrumb': [
                ('Parcours', reverse('parcours_web:accueil')),
                ('Admissions', None),
            ],
        })
        return ctx


class AdmissionCreateView(LoginRequiredMixin, CreateView):
    model = Admission
    form_class = AdmissionForm
    template_name = 'parcours/admission_form.html'

    def get_initial(self):
        initial = super().get_initial()
        if 'episode_pk' in self.kwargs:
            initial['episode_atu'] = self.kwargs['episode_pk']
        return initial

    def get_success_url(self):
        messages.success(self.request, 'Admission créée.')
        return reverse('parcours_web:admission_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        form.instance.id_utilisateur_enregistreur = self.request.user
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = 'Nouvelle admission'
        ctx['url_retour'] = reverse('parcours_web:admission_liste')
        ctx['breadcrumb'] = [
            ('Admissions', reverse('parcours_web:admission_liste')),
            ('Nouvelle', None),
        ]
        return ctx


class AdmissionUpdateView(LoginRequiredMixin, UpdateView):
    model = Admission
    form_class = AdmissionForm
    template_name = 'parcours/admission_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Admission modifiée.')
        return reverse('parcours_web:admission_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        url_detail = reverse('parcours_web:admission_detail', args=[self.object.pk])
        ctx['titre'] = f"Modifier — {self.object.numero_admission}"
        ctx['url_retour'] = url_detail
        ctx['breadcrumb'] = [
            ('Admissions', reverse('parcours_web:admission_liste')),
            (self.object.numero_admission, url_detail),
            ('Modifier', None),
        ]
        return ctx


class AdmissionDeleteView(LoginRequiredMixin, DeleteView):
    model = Admission
    template_name = 'parcours/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, 'Admission supprimée.')
        return reverse_lazy('parcours_web:admission_liste')

    def form_valid(self, form):
        self.object.delete()
        return HttpResponseRedirect(self.get_success_url())


class AdmissionDetailView(LoginRequiredMixin, DetailView):
    model = Admission
    template_name = 'parcours/admission_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': f"Admission {self.object.numero_admission}",
            'url_retour': reverse('parcours_web:admission_liste'),
            'url_update': 'parcours_web:admission_update',
            'url_delete': 'parcours_web:admission_delete',
            'hospitalisations': self.object.hospitalisations.order_by('-date_heure_entree'),
            'sorties': self.object.sorties.order_by('-date_heure'),
            'peut_valider': self.object.statut != 'valide',
            'url_valider': 'parcours_web:admission_valider',
            'url_hospitalisation_create': 'parcours_web:hospitalisation_create',
            'url_sortie_create': 'parcours_web:sortie_create',
        })
        return ctx


@login_required
def admission_valider(request, pk):
    if request.method != 'POST':
        return redirect('parcours_web:admission_detail', pk=pk)
    admission = get_object_or_404(Admission, pk=pk)
    admission.valider(utilisateur=request.user)
    messages.success(request, 'Admission validée.')
    return redirect('parcours_web:admission_detail', pk=pk)


# ╔════════════════════════════════════════════════════════════╗
# ║  HOSPITALISATION — CRUD                                    ║
# ╚════════════════════════════════════════════════════════════╝

class HospitalisationListView(LoginRequiredMixin, ListView):
    model = Hospitalisation
    template_name = 'parcours/hospitalisation_liste.html'
    paginate_by = 25
    ordering = ('-date_heure_entree',)

    def get_queryset(self):
        qs = Hospitalisation.objects.select_related('patient', 'service', 'chambre', 'lit')
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(
                Q(patient__numero_patient__icontains=q)
                | Q(patient__nom__icontains=q)
                | Q(patient__prenom__icontains=q)
            )
        actif = self.request.GET.get('actif')
        if actif == '1':
            qs = qs.filter(date_heure_sortie__isnull=True)
        elif actif == '0':
            qs = qs.filter(date_heure_sortie__isnull=False)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'form_recherche': SearchForm(self.request.GET or None),
            'q': self.request.GET.get('q', ''),
            'actif_filtre': self.request.GET.get('actif', ''),
            'titre': 'Hospitalisations',
            'url_create': 'parcours_web:hospitalisation_create',
            'url_update': 'parcours_web:hospitalisation_update',
            'url_delete': 'parcours_web:hospitalisation_delete',
            'url_detail': 'parcours_web:hospitalisation_detail',
            'url_import': 'parcours_web:hospitalisation_import',
            'url_export': 'parcours_web:hospitalisation_export',
            'breadcrumb': [
                ('Parcours', reverse('parcours_web:accueil')),
                ('Hospitalisations', None),
            ],
        })
        return ctx


class HospitalisationCreateView(LoginRequiredMixin, CreateView):
    model = Hospitalisation
    form_class = HospitalisationForm
    template_name = 'parcours/hospitalisation_form.html'

    def get_initial(self):
        initial = super().get_initial()
        if 'admission_pk' in self.kwargs:
            ad = get_object_or_404(Admission, pk=self.kwargs['admission_pk'])
            initial['admission'] = ad.pk
            initial['patient'] = ad.patient_id
        return initial

    def get_success_url(self):
        messages.success(self.request, 'Hospitalisation créée.')
        return reverse('parcours_web:hospitalisation_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        form.instance.id_utilisateur_validateur = self.request.user
        return super().form_valid(form)


class HospitalisationUpdateView(LoginRequiredMixin, UpdateView):
    model = Hospitalisation
    form_class = HospitalisationForm
    template_name = 'parcours/hospitalisation_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Hospitalisation modifiée.')
        return reverse('parcours_web:hospitalisation_detail', kwargs={'pk': self.object.pk})


class HospitalisationDeleteView(LoginRequiredMixin, DeleteView):
    model = Hospitalisation
    template_name = 'parcours/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, 'Hospitalisation supprimée.')
        return reverse_lazy('parcours_web:hospitalisation_liste')

    def form_valid(self, form):
        self.object.delete()
        return HttpResponseRedirect(self.get_success_url())


class HospitalisationDetailView(LoginRequiredMixin, DetailView):
    model = Hospitalisation
    template_name = 'parcours/hospitalisation_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': f"Hospitalisation — {self.object.patient.nom_complet}",
            'url_retour': reverse('parcours_web:hospitalisation_liste'),
            'url_update': 'parcours_web:hospitalisation_update',
            'url_delete': 'parcours_web:hospitalisation_delete',
            'mouvements': self.object.mouvements.order_by('-date_heure'),
            'sorties': self.object.sorties.order_by('-date_heure'),
            'deces': self.object.deces.order_by('-date_heure_deces'),
            'est_active': self.object.est_active(),
            'url_sortir': 'parcours_web:hospitalisation_sortir',
            'url_mouvement_create': 'parcours_web:mouvement_create',
            'url_sortie_create': 'parcours_web:sortie_create',
            'url_deces_create': 'parcours_web:deces_create',
        })
        return ctx


@login_required
def hospitalisation_sortir(request, pk):
    if request.method != 'POST':
        return redirect('parcours_web:hospitalisation_detail', pk=pk)
    hosp = get_object_or_404(Hospitalisation, pk=pk)
    hosp.sortir(utilisateur=request.user)
    messages.success(request, 'Hospitalisation clôturée. Lit libéré.')
    return redirect('parcours_web:hospitalisation_detail', pk=pk)


# ╔════════════════════════════════════════════════════════════╗
# ║  SORTIE — CRUD                                             ║
# ╚════════════════════════════════════════════════════════════╝

class SortieCreateView(LoginRequiredMixin, CreateView):
    model = Sortie
    form_class = SortieForm
    template_name = 'parcours/sortie_form.html'

    def get_initial(self):
        initial = super().get_initial()
        if 'admission_pk' in self.kwargs:
            ad = get_object_or_404(Admission, pk=self.kwargs['admission_pk'])
            initial['admission'] = ad.pk
            initial['patient'] = ad.patient_id
        if 'hospitalisation_pk' in self.kwargs:
            hosp = get_object_or_404(Hospitalisation, pk=self.kwargs['hospitalisation_pk'])
            initial['hospitalisation'] = hosp.pk
            initial['patient'] = hosp.patient_id
        return initial

    def get_success_url(self):
        messages.success(self.request, 'Sortie enregistrée.')
        return reverse('parcours_web:sortie_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = 'Nouvelle sortie'
        ctx['url_retour'] = reverse('parcours_web:hospitalisation_liste')
        return ctx


class SortieUpdateView(LoginRequiredMixin, UpdateView):
    model = Sortie
    form_class = SortieForm
    template_name = 'parcours/sortie_form.html'

    def get_success_url(self):
        return reverse('parcours_web:sortie_detail', kwargs={'pk': self.object.pk})


class SortieDetailView(LoginRequiredMixin, DetailView):
    model = Sortie
    template_name = 'parcours/sortie_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = f"Sortie — {self.object.patient.nom_complet}"
        ctx['url_retour'] = reverse('parcours_web:hospitalisation_liste')
        return ctx


# ╔════════════════════════════════════════════════════════════╗
# ║  DECES — CRUD                                              ║
# ╚════════════════════════════════════════════════════════════╝

class DecesListView(LoginRequiredMixin, ListView):
    model = Deces
    template_name = 'parcours/deces_liste.html'
    paginate_by = 25
    ordering = ('-date_heure_deces',)

    def get_queryset(self):
        qs = Deces.objects.select_related('patient')
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(
                Q(patient__numero_patient__icontains=q)
                | Q(patient__nom__icontains=q)
                | Q(cause_directe__icontains=q)
            )
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'form_recherche': SearchForm(self.request.GET or None),
            'q': self.request.GET.get('q', ''),
            'titre': 'Décès',
            'url_create': 'parcours_web:deces_create',
            'url_update': 'parcours_web:deces_update',
            'url_delete': 'parcours_web:deces_delete',
            'url_detail': 'parcours_web:deces_detail',
            'url_import': 'parcours_web:deces_import',
            'url_export': 'parcours_web:deces_export',
            'breadcrumb': [
                ('Parcours', reverse('parcours_web:accueil')),
                ('Décès', None),
            ],
        })
        return ctx


class DecesCreateView(LoginRequiredMixin, CreateView):
    model = Deces
    form_class = DecesForm
    template_name = 'parcours/deces_form.html'

    def get_initial(self):
        initial = super().get_initial()
        if 'episode_pk' in self.kwargs:
            initial['episode_atu'] = self.kwargs['episode_pk']
        if 'hospitalisation_pk' in self.kwargs:
            initial['hospitalisation'] = self.kwargs['hospitalisation_pk']
        return initial

    def get_success_url(self):
        messages.success(self.request, 'Décès enregistré.')
        return reverse('parcours_web:deces_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = 'Nouveau décès'
        ctx['url_retour'] = reverse('parcours_web:deces_liste')
        return ctx


class DecesUpdateView(LoginRequiredMixin, UpdateView):
    model = Deces
    form_class = DecesForm
    template_name = 'parcours/deces_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Décès modifié.')
        return reverse('parcours_web:deces_detail', kwargs={'pk': self.object.pk})


class DecesDeleteView(LoginRequiredMixin, DeleteView):
    model = Deces
    template_name = 'parcours/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, 'Décès supprimé.')
        return reverse_lazy('parcours_web:deces_liste')

    def form_valid(self, form):
        self.object.delete()
        return HttpResponseRedirect(self.get_success_url())


class DecesDetailView(LoginRequiredMixin, DetailView):
    model = Deces
    template_name = 'parcours/deces_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = f"Décès — {self.object.patient.nom_complet}"
        ctx['url_retour'] = reverse('parcours_web:deces_liste')
        return ctx


# ╔════════════════════════════════════════════════════════════╗
# ║  LIT — CRUD                                                ║
# ╚════════════════════════════════════════════════════════════╝

class LitListView(LoginRequiredMixin, ListView):
    model = Lit
    template_name = 'parcours/lit_liste.html'
    paginate_by = 50
    ordering = ('service__nom', 'numero_lit')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': 'Lits',
            'url_create': 'parcours_web:lit_create',
            'url_update': 'parcours_web:lit_update',
            'url_delete': 'parcours_web:lit_delete',
            'url_import': 'parcours_web:lit_import',
            'url_export': 'parcours_web:lit_export',
            'breadcrumb': [
                ('Parcours', reverse('parcours_web:accueil')),
                ('Lits', None),
            ],
        })
        return ctx


class LitCreateView(LoginRequiredMixin, CreateView):
    model = Lit
    form_class = LitForm
    template_name = 'parcours/lit_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Lit créé.')
        return reverse_lazy('parcours_web:lit_liste')


class LitUpdateView(LoginRequiredMixin, UpdateView):
    model = Lit
    form_class = LitForm
    template_name = 'parcours/lit_form.html'

    def get_success_url(self):
        return reverse_lazy('parcours_web:lit_liste')


class LitDeleteView(LoginRequiredMixin, DeleteView):
    model = Lit
    template_name = 'parcours/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, 'Lit supprimé.')
        return reverse_lazy('parcours_web:lit_liste')

    def form_valid(self, form):
        self.object.delete()
        return HttpResponseRedirect(self.get_success_url())


# ╔════════════════════════════════════════════════════════════╗
# ║  UNITE — CRUD                                              ║
# ╚════════════════════════════════════════════════════════════╝

class UniteListView(LoginRequiredMixin, ListView):
    model = Unite
    template_name = 'parcours/unite_liste.html'
    paginate_by = 50
    ordering = ('service__nom', 'nom')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': 'Unités',
            'url_create': 'parcours_web:unite_create',
            'url_update': 'parcours_web:unite_update',
            'url_delete': 'parcours_web:unite_delete',
            'breadcrumb': [
                ('Parcours', reverse('parcours_web:accueil')),
                ('Unités', None),
            ],
        })
        return ctx


class UniteCreateView(LoginRequiredMixin, CreateView):
    model = Unite
    form_class = UniteForm
    template_name = 'parcours/unite_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Unité créée.')
        return reverse_lazy('parcours_web:unite_liste')


class UniteUpdateView(LoginRequiredMixin, UpdateView):
    model = Unite
    form_class = UniteForm
    template_name = 'parcours/unite_form.html'

    def get_success_url(self):
        return reverse_lazy('parcours_web:unite_liste')


class UniteDeleteView(LoginRequiredMixin, DeleteView):
    model = Unite
    template_name = 'parcours/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, 'Unité supprimée.')
        return reverse_lazy('parcours_web:unite_liste')

    def form_valid(self, form):
        self.object.delete()
        return HttpResponseRedirect(self.get_success_url())


# ╔════════════════════════════════════════════════════════════╗
# ║  MOUVEMENT PATIENT — CRUD                                  ║
# ╚════════════════════════════════════════════════════════════╝

class MouvementPatientCreateView(LoginRequiredMixin, CreateView):
    model = MouvementPatient
    form_class = MouvementPatientForm
    template_name = 'parcours/mouvement_form.html'

    def get_initial(self):
        initial = super().get_initial()
        if 'hospitalisation_pk' in self.kwargs:
            initial['hospitalisation'] = self.kwargs['hospitalisation_pk']
        return initial

    def form_valid(self, form):
        form.instance.id_utilisateur = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        messages.success(self.request, 'Mouvement enregistré.')
        return reverse('parcours_web:hospitalisation_detail',
                       kwargs={'pk': self.object.hospitalisation.pk})


# ╔════════════════════════════════════════════════════════════╗
# ║  IMPORT / EXPORT — vues factorisées                        ║
# ╚════════════════════════════════════════════════════════════╝

def _vue_import(request, *, modele, form_class, titre, url_liste_name,
                modele_label, config_fk=None, fallbacks=None):
    colonnes = COLONNES_IMPORT_EXPORT[modele_label]
    ctx_commun = {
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
                    rapport = valider_import(fichier, form_class,
                                             config_fk=config_fk, fallbacks=fallbacks)
                else:
                    rapport = executer_import(fichier, form_class,
                                              config_fk=config_fk, fallbacks=fallbacks)
                    if rapport.tous_valides:
                        messages.success(request, f'{rapport.nb_valides} ligne(s) importée(s).')
                    else:
                        messages.warning(
                            request,
                            f'{rapport.nb_valides} importée(s), {rapport.nb_invalides} en erreur.',
                        )
                return render(request, 'parcours/import.html',
                              {**ctx_commun, 'form': form, 'rapport': rapport})
            except Exception as e:
                messages.error(request, f'Erreur lors de la lecture du fichier : {e}')
    else:
        form = ImportFileForm()
    return render(request, 'parcours/import.html', {**ctx_commun, 'form': form})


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
    return render(request, 'parcours/export.html', {
        'form': form,
        'titre': f'Exporter — {modele._meta.verbose_name_plural}',
        'url_retour': url_liste_name,
        'colonnes': [nom for _, nom in colonnes],
        'breadcrumb': [(modele._meta.verbose_name_plural, url_liste_name), ('Exporter', None)],
    })


# ─── Wrappers import/export ──────────────────────────────────

@login_required
def atu_import(request):
    return _vue_import(
        request, modele=EpisodeATU, form_class=EpisodeATUImportForm,
        titre='Épisodes ATU', url_liste_name='parcours_web:atu_liste',
        modele_label='EpisodeATU', config_fk=FK_CONFIG['EpisodeATU'],
    )


@login_required
def atu_export(request):
    return _vue_export(request, modele=EpisodeATU, modele_label='EpisodeATU',
                       prefixe='atu', url_liste_name='parcours_web:atu_liste')


@login_required
def admission_import(request):
    return _vue_import(
        request, modele=Admission, form_class=AdmissionImportForm,
        titre='Admissions', url_liste_name='parcours_web:admission_liste',
        modele_label='Admission', config_fk=FK_CONFIG['Admission'],
    )


@login_required
def admission_export(request):
    return _vue_export(request, modele=Admission, modele_label='Admission',
                       prefixe='admissions',
                       url_liste_name='parcours_web:admission_liste')


@login_required
def hospitalisation_import(request):
    return _vue_import(
        request, modele=Hospitalisation, form_class=HospitalisationImportForm,
        titre='Hospitalisations', url_liste_name='parcours_web:hospitalisation_liste',
        modele_label='Hospitalisation', config_fk=FK_CONFIG['Hospitalisation'],
    )


@login_required
def hospitalisation_export(request):
    return _vue_export(request, modele=Hospitalisation, modele_label='Hospitalisation',
                       prefixe='hospitalisations',
                       url_liste_name='parcours_web:hospitalisation_liste')


@login_required
def lit_import(request):
    return _vue_import(
        request, modele=Lit, form_class=LitImportForm,
        titre='Lits', url_liste_name='parcours_web:lit_liste',
        modele_label='Lit', config_fk=FK_CONFIG['Lit'],
    )


@login_required
def lit_export(request):
    return _vue_export(request, modele=Lit, modele_label='Lit',
                       prefixe='lits', url_liste_name='parcours_web:lit_liste')


@login_required
def deces_import(request):
    return _vue_import(
        request, modele=Deces, form_class=DecesImportForm,
        titre='Décès', url_liste_name='parcours_web:deces_liste',
        modele_label='Deces', config_fk=FK_CONFIG['Deces'],
    )


@login_required
def deces_export(request):
    return _vue_export(request, modele=Deces, modele_label='Deces',
                       prefixe='deces', url_liste_name='parcours_web:deces_liste')


# ╔════════════════════════════════════════════════════════════╗
# ║  API JSON interne (AJAX)                                   ║
# ╚════════════════════════════════════════════════════════════╝

@login_required
def api_lits_disponibles(request):
    """GET /parcours/api/lits-disponibles/?service=<uuid>"""
    qs = Lit.objects.filter(
        hospitalisations__date_heure_sortie__isnull=True
    ).distinct().select_related('service', 'chambre')
    service_id = request.GET.get('service')
    if service_id:
        qs = qs.filter(service_id=service_id)
    return JsonResponse({
        'results': [
            {'id': str(l.pk), 'numero': l.numero_lit,
             'service': l.service.nom if l.service else '',
             'chambre': l.chambre.numero if l.chambre else ''}
            for l in qs[:100]
        ],
    })

