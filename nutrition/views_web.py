from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse, reverse_lazy
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView,
)

from core.forms import SearchForm
from core.imports import (
    valider_import, executer_import,
    exporter_csv, exporter_xlsx, exporter_lignes,
)
from patients.models import Patient
from .models import Allaitement, Alimentation, VaccinationPev, VaccinationHorsPev
from .forms import (
    AllaitementForm, AllaitementImportForm,
    AlimentationForm, AlimentationImportForm,
    VaccinationPevForm, VaccinationPevImportForm,
    VaccinationHorsPevForm, VaccinationHorsPevImportForm,
    ImportFileForm, ExportForm,
    FK_CONFIG, COLONNES_IMPORT_EXPORT, ORDRE_EXPORT, exemple_ligne_pour,
)


# ===========================================================================
# Accueil
# ===========================================================================
@login_required
def accueil(request):
    return render(request, 'nutrition/accueil.html', {
        'total_allaitements': Allaitement.objects.count(),
        'total_alimentations': Alimentation.objects.count(),
        'total_vaccinations_pev': VaccinationPev.objects.count(),
        'total_vaccinations_hors_pev': VaccinationHorsPev.objects.count(),
        'titre': 'Nutrition & Vaccination',
        'breadcrumb_items': [('Nutrition', None)],
    })


# ===========================================================================
# API interne (AJAX)
# ===========================================================================
@login_required
def api_patients(request):
    q = request.GET.get('q', '').strip()
    qs = Patient.objects.order_by('nom', 'prenom')[:20]
    if q:
        qs = Patient.objects.filter(
            Q(numero_patient__icontains=q) | Q(nom__icontains=q) | Q(prenom__icontains=q)
        ).order_by('nom', 'prenom')[:20]
    return JsonResponse({
        'results': [
            {'id': str(p.pk), 'numero_patient': p.numero_patient,
             'nom_complet': p.nom_complet, 'age_mois': p.age_mois}
            for p in qs
        ],
    })


# ===========================================================================
# Allaitement — CRUD
# ===========================================================================
class AllaitementListView(LoginRequiredMixin, ListView):
    model = Allaitement
    template_name = 'nutrition/allaitement_liste.html'
    paginate_by = 25
    ordering = ('patient__numero_patient',)

    def get_queryset(self):
        qs = Allaitement.objects.select_related('patient')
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
            'titre': 'Allaitements',
            'form_recherche': SearchForm(self.request.GET or None),
            'q': self.request.GET.get('q', ''),
            'url_create': 'nutrition_web:allaitement_create',
            'url_update': 'nutrition_web:allaitement_update',
            'url_delete': 'nutrition_web:allaitement_delete',
            'url_detail': 'nutrition_web:allaitement_detail',
            'url_import': 'nutrition_web:allaitement_import',
            'url_export': 'nutrition_web:allaitement_export',
            'breadcrumb_items': [('Nutrition', reverse('nutrition_web:accueil')), ('Allaitements', None)],
        })
        return ctx


class AllaitementDetailView(LoginRequiredMixin, DetailView):
    model = Allaitement
    template_name = 'nutrition/detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': f"Allaitement — {self.object.patient.nom_complet}",
            'url_retour': reverse('nutrition_web:allaitement_liste'),
            'url_update': 'nutrition_web:allaitement_update',
            'url_delete': 'nutrition_web:allaitement_delete',
            'breadcrumb_items': [
                ('Nutrition', reverse('nutrition_web:accueil')),
                ('Allaitements', reverse('nutrition_web:allaitement_liste')),
                (self.object.patient.nom_complet, None),
            ],
            'objet_type': 'allaitement',
        })
        return ctx


class AllaitementCreateView(LoginRequiredMixin, CreateView):
    model = Allaitement
    form_class = AllaitementForm
    template_name = 'nutrition/allaitement_form.html'

    def get_initial(self):
        init = super().get_initial()
        patient_pk = self.request.GET.get('patient')
        if patient_pk:
            init['patient'] = Patient.objects.filter(pk=patient_pk).first()
        return init
    
    def form_valid(self, form):
        if self.request.user.is_authenticated and not form.instance.cree_par_id:
            form.instance.cree_par = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        messages.success(self.request, 'Allaitement enregistré.')
        return reverse('nutrition_web:allaitement_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': getattr(self, 'titre_page', None) or 'Nouvel allaitement',
            'url_retour': reverse('nutrition_web:allaitement_liste'),
            'breadcrumb_items': [
                ('Nutrition', reverse('nutrition_web:accueil')),
                ('Allaitements', reverse('nutrition_web:allaitement_liste')),
                ('Nouveau', None),
            ],
        })
        return ctx


class AllaitementUpdateView(LoginRequiredMixin, UpdateView):
    model = Allaitement
    form_class = AllaitementForm
    template_name = 'nutrition/allaitement_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Allaitement modifié.')
        return reverse('nutrition_web:allaitement_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        url_detail = reverse('nutrition_web:allaitement_detail', args=[self.object.pk])
        ctx.update({
            'titre': getattr(self, 'titre_page', None) or f'Modifier — {self.object.patient.nom_complet}',
            'url_retour': url_detail,
            'breadcrumb_items': [
                ('Nutrition', reverse('nutrition_web:accueil')),
                ('Allaitements', reverse('nutrition_web:allaitement_liste')),
                (self.object.patient.nom_complet, url_detail),
                ('Modifier', None),
            ],
        })
        return ctx


class AllaitementDeleteView(LoginRequiredMixin, DeleteView):
    model = Allaitement
    template_name = 'nutrition/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, 'Allaitement supprimé.')
        return reverse_lazy('nutrition_web:allaitement_liste')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': f'Supprimer — Allaitement de {self.object.patient.nom_complet}',
            'url_retour': reverse('nutrition_web:allaitement_liste'),
            'breadcrumb_items': [
                ('Nutrition', reverse('nutrition_web:accueil')),
                ('Allaitements', reverse('nutrition_web:allaitement_liste')),
                ('Supprimer', None),
            ],
        })
        return ctx


# ===========================================================================
# Alimentation — CRUD
# ===========================================================================
class AlimentationListView(LoginRequiredMixin, ListView):
    model = Alimentation
    template_name = 'nutrition/alimentation_liste.html'
    paginate_by = 25
    ordering = ('-created_at',)

    def get_queryset(self):
        qs = Alimentation.objects.select_related('patient')
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(
                Q(patient__numero_patient__icontains=q)
                | Q(patient__nom__icontains=q)
                | Q(type_alimentation__icontains=q)
            )
        patient_id = self.request.GET.get('patient')
        if patient_id:
            qs = qs.filter(patient_id=patient_id)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': 'Alimentations',
            'form_recherche': SearchForm(self.request.GET or None),
            'q': self.request.GET.get('q', ''),
            'url_create': 'nutrition_web:alimentation_create',
            'url_update': 'nutrition_web:alimentation_update',
            'url_delete': 'nutrition_web:alimentation_delete',
            'url_detail': 'nutrition_web:alimentation_detail',
            'url_import': 'nutrition_web:alimentation_import',
            'url_export': 'nutrition_web:alimentation_export',
            'breadcrumb_items': [('Nutrition', reverse('nutrition_web:accueil')), ('Alimentations', None)],
        })
        return ctx


class AlimentationDetailView(LoginRequiredMixin, DetailView):
    model = Alimentation
    template_name = 'nutrition/detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': f"Alimentation — {self.object.patient.nom_complet}",
            'url_retour': reverse('nutrition_web:alimentation_liste'),
            'url_update': 'nutrition_web:alimentation_update',
            'url_delete': 'nutrition_web:alimentation_delete',
            'breadcrumb_items': [
                ('Nutrition', reverse('nutrition_web:accueil')),
                ('Alimentations', reverse('nutrition_web:alimentation_liste')),
                (self.object.patient.nom_complet, None),
            ],
            'objet_type': 'alimentation',
        })
        return ctx


class AlimentationCreateView(LoginRequiredMixin, CreateView):
    model = Alimentation
    form_class = AlimentationForm
    template_name = 'nutrition/alimentation_form.html'

    def get_initial(self):
        init = super().get_initial()
        patient_pk = self.request.GET.get('patient')
        if patient_pk:
            init['patient'] = Patient.objects.filter(pk=patient_pk).first()
        return init
    
    def form_valid(self, form):
        if self.request.user.is_authenticated and not form.instance.cree_par_id:
            form.instance.cree_par = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        messages.success(self.request, 'Alimentation enregistrée.')
        return reverse('nutrition_web:alimentation_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': getattr(self, 'titre_page', None) or 'Nouvelle alimentation',
            'url_retour': reverse('nutrition_web:alimentation_liste'),
            'breadcrumb_items': [
                ('Nutrition', reverse('nutrition_web:accueil')),
                ('Alimentations', reverse('nutrition_web:alimentation_liste')),
                ('Nouveau', None),
            ],
        })
        return ctx


class AlimentationUpdateView(LoginRequiredMixin, UpdateView):
    model = Alimentation
    form_class = AlimentationForm
    template_name = 'nutrition/alimentation_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Alimentation modifiée.')
        return reverse('nutrition_web:alimentation_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        url_detail = reverse('nutrition_web:alimentation_detail', args=[self.object.pk])
        ctx.update({
            'titre': getattr(self, 'titre_page', None) or f'Modifier — {self.object.patient.nom_complet}',
            'url_retour': url_detail,
            'breadcrumb_items': [
                ('Nutrition', reverse('nutrition_web:accueil')),
                ('Alimentations', reverse('nutrition_web:alimentation_liste')),
                (self.object.patient.nom_complet, url_detail),
                ('Modifier', None),
            ],
        })
        return ctx


class AlimentationDeleteView(LoginRequiredMixin, DeleteView):
    model = Alimentation
    template_name = 'nutrition/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, 'Alimentation supprimée.')
        return reverse_lazy('nutrition_web:alimentation_liste')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': f'Supprimer — Alimentation de {self.object.patient.nom_complet}',
            'url_retour': reverse('nutrition_web:alimentation_liste'),
            'breadcrumb_items': [
                ('Nutrition', reverse('nutrition_web:accueil')),
                ('Alimentations', reverse('nutrition_web:alimentation_liste')),
                ('Supprimer', None),
            ],
        })
        return ctx


# ===========================================================================
# VaccinationPev — CRUD
# ===========================================================================
class VaccinationPevListView(LoginRequiredMixin, ListView):
    model = VaccinationPev
    template_name = 'nutrition/vaccination_pev_liste.html'
    paginate_by = 25
    ordering = ('patient__numero_patient',)

    def get_queryset(self):
        qs = VaccinationPev.objects.select_related('patient')
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(
                Q(patient__numero_patient__icontains=q)
                | Q(patient__nom__icontains=q)
                | Q(carnet_ref__icontains=q)
            )
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': 'Vaccinations PEV',
            'form_recherche': SearchForm(self.request.GET or None),
            'q': self.request.GET.get('q', ''),
            'url_create': 'nutrition_web:vaccination_pev_create',
            'url_update': 'nutrition_web:vaccination_pev_update',
            'url_delete': 'nutrition_web:vaccination_pev_delete',
            'url_detail': 'nutrition_web:vaccination_pev_detail',
            'url_import': 'nutrition_web:vaccination_pev_import',
            'url_export': 'nutrition_web:vaccination_pev_export',
            'breadcrumb_items': [('Nutrition', reverse('nutrition_web:accueil')), ('Vaccinations PEV', None)],
        })
        return ctx


class VaccinationPevDetailView(LoginRequiredMixin, DetailView):
    model = VaccinationPev
    template_name = 'nutrition/detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': f"Vaccination PEV — {self.object.patient.nom_complet}",
            'url_retour': reverse('nutrition_web:vaccination_pev_liste'),
            'url_update': 'nutrition_web:vaccination_pev_update',
            'url_delete': 'nutrition_web:vaccination_pev_delete',
            'breadcrumb_items': [
                ('Nutrition', reverse('nutrition_web:accueil')),
                ('Vaccinations PEV', reverse('nutrition_web:vaccination_pev_liste')),
                (self.object.patient.nom_complet, None),
            ],
            'objet_type': 'vaccination_pev',
        })
        return ctx


class VaccinationPevCreateView(LoginRequiredMixin, CreateView):
    model = VaccinationPev
    form_class = VaccinationPevForm
    template_name = 'nutrition/vaccination_pev_form.html'

    def get_initial(self):
        init = super().get_initial()
        patient_pk = self.request.GET.get('patient')
        if patient_pk:
            init['patient'] = Patient.objects.filter(pk=patient_pk).first()
        return init
    
    def form_valid(self, form):
        if self.request.user.is_authenticated and not form.instance.cree_par_id:
            form.instance.cree_par = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        messages.success(self.request, 'Vaccination PEV enregistrée.')
        return reverse('nutrition_web:vaccination_pev_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': getattr(self, 'titre_page', None) or 'Nouvelle vaccination PEV',
            'url_retour': reverse('nutrition_web:vaccination_pev_liste'),
            'breadcrumb_items': [
                ('Nutrition', reverse('nutrition_web:accueil')),
                ('Vaccinations PEV', reverse('nutrition_web:vaccination_pev_liste')),
                ('Nouveau', None),
            ],
        })
        return ctx


class VaccinationPevUpdateView(LoginRequiredMixin, UpdateView):
    model = VaccinationPev
    form_class = VaccinationPevForm
    template_name = 'nutrition/vaccination_pev_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Vaccination PEV modifiée.')
        return reverse('nutrition_web:vaccination_pev_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        url_detail = reverse('nutrition_web:vaccination_pev_detail', args=[self.object.pk])
        ctx.update({
            'titre': getattr(self, 'titre_page', None) or f'Modifier — {self.object.patient.nom_complet}',
            'url_retour': url_detail,
            'breadcrumb_items': [
                ('Nutrition', reverse('nutrition_web:accueil')),
                ('Vaccinations PEV', reverse('nutrition_web:vaccination_pev_liste')),
                (self.object.patient.nom_complet, url_detail),
                ('Modifier', None),
            ],
        })
        return ctx


class VaccinationPevDeleteView(LoginRequiredMixin, DeleteView):
    model = VaccinationPev
    template_name = 'nutrition/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, 'Vaccination PEV supprimée.')
        return reverse_lazy('nutrition_web:vaccination_pev_liste')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': f'Supprimer — Vaccination PEV de {self.object.patient.nom_complet}',
            'url_retour': reverse('nutrition_web:vaccination_pev_liste'),
            'breadcrumb_items': [
                ('Nutrition', reverse('nutrition_web:accueil')),
                ('Vaccinations PEV', reverse('nutrition_web:vaccination_pev_liste')),
                ('Supprimer', None),
            ],
        })
        return ctx


# ===========================================================================
# VaccinationHorsPev — CRUD
# ===========================================================================
class VaccinationHorsPevListView(LoginRequiredMixin, ListView):
    model = VaccinationHorsPev
    template_name = 'nutrition/vaccination_hors_pev_liste.html'
    paginate_by = 25
    ordering = ('patient__numero_patient', '-date')

    def get_queryset(self):
        qs = VaccinationHorsPev.objects.select_related('patient')
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(
                Q(patient__numero_patient__icontains=q)
                | Q(patient__nom__icontains=q)
                | Q(vaccin__icontains=q)
                | Q(lieu__icontains=q)
            )
        patient_id = self.request.GET.get('patient')
        if patient_id:
            qs = qs.filter(patient_id=patient_id)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': 'Vaccinations hors PEV',
            'form_recherche': SearchForm(self.request.GET or None),
            'q': self.request.GET.get('q', ''),
            'url_create': 'nutrition_web:vaccination_hors_pev_create',
            'url_update': 'nutrition_web:vaccination_hors_pev_update',
            'url_delete': 'nutrition_web:vaccination_hors_pev_delete',
            'url_detail': 'nutrition_web:vaccination_hors_pev_detail',
            'url_import': 'nutrition_web:vaccination_hors_pev_import',
            'url_export': 'nutrition_web:vaccination_hors_pev_export',
            'breadcrumb_items': [('Nutrition', reverse('nutrition_web:accueil')), ('Vaccinations hors PEV', None)],
        })
        return ctx


class VaccinationHorsPevDetailView(LoginRequiredMixin, DetailView):
    model = VaccinationHorsPev
    template_name = 'nutrition/detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': f"Vaccination hors PEV — {self.object.patient.nom_complet}",
            'url_retour': reverse('nutrition_web:vaccination_hors_pev_liste'),
            'url_update': 'nutrition_web:vaccination_hors_pev_update',
            'url_delete': 'nutrition_web:vaccination_hors_pev_delete',
            'breadcrumb_items': [
                ('Nutrition', reverse('nutrition_web:accueil')),
                ('Vaccinations hors PEV', reverse('nutrition_web:vaccination_hors_pev_liste')),
                (self.object.patient.nom_complet, None),
            ],
            'objet_type': 'vaccination_hors_pev',
        })
        return ctx


class VaccinationHorsPevCreateView(LoginRequiredMixin, CreateView):
    model = VaccinationHorsPev
    form_class = VaccinationHorsPevForm
    template_name = 'nutrition/vaccination_hors_pev_form.html'

    def get_initial(self):
        init = super().get_initial()
        patient_pk = self.request.GET.get('patient')
        if patient_pk:
            init['patient'] = Patient.objects.filter(pk=patient_pk).first()
        return init

    def form_valid(self, form):
        if self.request.user.is_authenticated and not form.instance.cree_par_id:
            form.instance.cree_par = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        messages.success(self.request, 'Vaccination hors PEV enregistrée.')
        return reverse('nutrition_web:vaccination_hors_pev_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': getattr(self, 'titre_page', None) or 'Nouvelle vaccination hors PEV',
            'url_retour': reverse('nutrition_web:vaccination_hors_pev_liste'),
            'breadcrumb_items': [
                ('Nutrition', reverse('nutrition_web:accueil')),
                ('Vaccinations hors PEV', reverse('nutrition_web:vaccination_hors_pev_liste')),
                ('Nouveau', None),
            ],
        })
        return ctx


class VaccinationHorsPevUpdateView(LoginRequiredMixin, UpdateView):
    model = VaccinationHorsPev
    form_class = VaccinationHorsPevForm
    template_name = 'nutrition/vaccination_hors_pev_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Vaccination hors PEV modifiée.')
        return reverse('nutrition_web:vaccination_hors_pev_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        url_detail = reverse('nutrition_web:vaccination_hors_pev_detail', args=[self.object.pk])
        ctx.update({
            'titre': getattr(self, 'titre_page', None) or f'Modifier — {self.object.patient.nom_complet}',
            'url_retour': url_detail,
            'breadcrumb_items': [
                ('Nutrition', reverse('nutrition_web:accueil')),
                ('Vaccinations hors PEV', reverse('nutrition_web:vaccination_hors_pev_liste')),
                (self.object.patient.nom_complet, url_detail),
                ('Modifier', None),
            ],
        })
        return ctx


class VaccinationHorsPevDeleteView(LoginRequiredMixin, DeleteView):
    model = VaccinationHorsPev
    template_name = 'nutrition/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, 'Vaccination hors PEV supprimée.')
        return reverse_lazy('nutrition_web:vaccination_hors_pev_liste')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': f'Supprimer — Vaccination hors PEV de {self.object.patient.nom_complet}',
            'url_retour': reverse('nutrition_web:vaccination_hors_pev_liste'),
            'breadcrumb_items': [
                ('Nutrition', reverse('nutrition_web:accueil')),
                ('Vaccinations hors PEV', reverse('nutrition_web:vaccination_hors_pev_liste')),
                ('Supprimer', None),
            ],
        })
        return ctx


# ===========================================================================
# Import / Export (factorisés)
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
                return render(request, 'nutrition/import.html', {
                    'form': form, 'rapport': rapport, 'titre': titre,
                    'url_retour': reverse(url_liste_name),
                    'colonnes_exemple': colonnes_exemple,
                    'exemple_ligne': exemple_ligne,
                    'breadcrumb_items': [(titre, reverse(url_liste_name)), ('Importer', None)],
                })
            except Exception as e:
                messages.error(request, f'Erreur lors de la lecture du fichier : {e}')
    else:
        form = ImportFileForm()

    return render(request, 'nutrition/import.html', {
        'form': form, 'titre': titre,
        'url_retour': reverse(url_liste_name),
        'colonnes_exemple': colonnes_exemple, 'exemple_ligne': exemple_ligne,
        'breadcrumb_items': [(titre, reverse(url_liste_name)), ('Importer', None)],
    })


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
    return render(request, 'nutrition/export.html', {
        'form': form,
        'titre': f'Exporter — {modele._meta.verbose_name_plural}',
        'url_retour': reverse(url_liste_name),
        'colonnes': [nom for _, nom in colonnes],
        'breadcrumb_items': [(modele._meta.verbose_name_plural, reverse(url_liste_name)), ('Exporter', None)],
    })


@login_required
def allaitement_import(request):
    return _vue_import(
        request, modele=Allaitement, form_class=AllaitementImportForm,
        titre='Allaitements', url_liste_name='nutrition_web:allaitement_liste',
        modele_label='Allaitement', config_fk=FK_CONFIG['Allaitement'],
    )


@login_required
def allaitement_export(request):
    return _vue_export(request, modele=Allaitement, modele_label='Allaitement',
                       prefixe='allaitements', url_liste_name='nutrition_web:allaitement_liste')


@login_required
def alimentation_import(request):
    return _vue_import(
        request, modele=Alimentation, form_class=AlimentationImportForm,
        titre='Alimentations', url_liste_name='nutrition_web:alimentation_liste',
        modele_label='Alimentation', config_fk=FK_CONFIG['Alimentation'],
    )


@login_required
def alimentation_export(request):
    return _vue_export(request, modele=Alimentation, modele_label='Alimentation',
                       prefixe='alimentations', url_liste_name='nutrition_web:alimentation_liste')


@login_required
def vaccination_pev_import(request):
    return _vue_import(
        request, modele=VaccinationPev, form_class=VaccinationPevImportForm,
        titre='Vaccinations PEV', url_liste_name='nutrition_web:vaccination_pev_liste',
        modele_label='VaccinationPev', config_fk=FK_CONFIG['VaccinationPev'],
    )


@login_required
def vaccination_pev_export(request):
    return _vue_export(request, modele=VaccinationPev, modele_label='VaccinationPev',
                       prefixe='vaccinations_pev', url_liste_name='nutrition_web:vaccination_pev_liste')


@login_required
def vaccination_hors_pev_import(request):
    return _vue_import(
        request, modele=VaccinationHorsPev, form_class=VaccinationHorsPevImportForm,
        titre='Vaccinations hors PEV', url_liste_name='nutrition_web:vaccination_hors_pev_liste',
        modele_label='VaccinationHorsPev', config_fk=FK_CONFIG['VaccinationHorsPev'],
    )


@login_required
def vaccination_hors_pev_export(request):
    return _vue_export(request, modele=VaccinationHorsPev, modele_label='VaccinationHorsPev',
                       prefixe='vaccinations_hors_pev', url_liste_name='nutrition_web:vaccination_hors_pev_liste')
    
