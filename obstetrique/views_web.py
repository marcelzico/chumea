from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render
from django.urls import reverse, reverse_lazy
from django.shortcuts import render, redirect
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView,
)

from core.forms import SearchForm
from core.imports import (
    valider_import, executer_import,
    exporter_csv, exporter_xlsx, exporter_lignes,
)
from patients.models import Patient
from .models import Grossesse, Accouchement
from .forms import (
    GrossesseForm, AccouchementForm,
    GrossesseImportForm, AccouchementImportForm,
    ImportFileForm, ExportForm,
    FK_CONFIG, COLONNES_IMPORT_EXPORT, ORDRE_EXPORT, exemple_ligne_pour,
)
from .constants import SEROLOGIE_ITEMS, SEROLOGIE_RESULTAT_CHOICES


# ===========================================================================
# Accueil
# ===========================================================================
@login_required
def accueil(request):
    return render(request, 'obstetrique/accueil.html', {
        'titre': 'Obstétrique',
        'total_grossesses': Grossesse.objects.count(),
        'total_accouchements': Accouchement.objects.count(),
        'breadcrumb': [('Obstétrique', None)],
    })


# ===========================================================================
# Détail — vue synthèse pour un patient (grossesses + accouchements)
# ===========================================================================
class PatientObstetriqueDetailView(LoginRequiredMixin, DetailView):
    """Vue détail : liste les grossesses + accouchements d'un patient."""
    model = Patient
    template_name = 'obstetrique/detail.html'
    context_object_name = 'patient'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': f'Obstétrique — {self.object.nom_complet}',
            'url_retour': reverse('patients_web:patient_detail', args=[self.object.pk]),
            'grossesses': self.object.grossesses.order_by('-created_at'),
            'accouchements': self.object.accouchements.order_by('-created_at'),
            'breadcrumb': [
                ('Patients', reverse('patients_web:patient_liste')),
                (self.object.nom_complet, reverse('patients_web:patient_detail', args=[self.object.pk])),
                ('Obstétrique', None),
            ],
        })
        return ctx


# ===========================================================================
# Listes
# ===========================================================================
class GrossesseListView(LoginRequiredMixin, ListView):
    model = Grossesse
    template_name = 'obstetrique/grossesse_liste.html'
    paginate_by = 25
    ordering = ('-created_at',)

    def get_queryset(self):
        qs = Grossesse.objects.select_related('patient')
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
            'titre': 'Grossesses',
            'url_create': 'obstetrique_web:grossesse_create',
            'url_update': 'obstetrique_web:grossesse_update',
            'url_delete': 'obstetrique_web:grossesse_delete',
            'url_detail': 'obstetrique_web:grossesse_detail',
            'url_import': 'obstetrique_web:grossesse_import',
            'url_export': 'obstetrique_web:grossesse_export',
            'breadcrumb': [('Obstétrique', reverse('obstetrique_web:accueil')), ('Grossesses', None)],
        })
        return ctx


class AccouchementListView(LoginRequiredMixin, ListView):
    model = Accouchement
    template_name = 'obstetrique/accouchement_liste.html'
    paginate_by = 25
    ordering = ('-created_at',)

    def get_queryset(self):
        qs = Accouchement.objects.select_related('patient')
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
            'titre': 'Accouchements',
            'url_create': 'obstetrique_web:accouchement_create',
            'url_update': 'obstetrique_web:accouchement_update',
            'url_delete': 'obstetrique_web:accouchement_delete',
            'url_detail': 'obstetrique_web:accouchement_detail',
            'url_import': 'obstetrique_web:accouchement_import',
            'url_export': 'obstetrique_web:accouchement_export',
            'breadcrumb': [('Obstétrique', reverse('obstetrique_web:accueil')), ('Accouchements', None)],
        })
        return ctx


# ===========================================================================
# Détail
# ===========================================================================
class GrossesseDetailView(LoginRequiredMixin, DetailView):
    model = Grossesse
    template_name = 'obstetrique/grossesse_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': f'Grossesse — {self.object.patient.nom_complet}',
            'url_retour': reverse('obstetrique_web:grossesse_liste'),
            'url_update': 'obstetrique_web:grossesse_update',
            'url_delete': 'obstetrique_web:grossesse_delete',
            'breadcrumb': [
                ('Obstétrique', reverse('obstetrique_web:accueil')),
                ('Grossesses', reverse('obstetrique_web:grossesse_liste')),
                (self.object.patient.numero_patient, None),
            ],
        })
        return ctx


class AccouchementDetailView(LoginRequiredMixin, DetailView):
    model = Accouchement
    template_name = 'obstetrique/accouchement_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': f'Accouchement — {self.object.patient.nom_complet}',
            'url_retour': reverse('obstetrique_web:accouchement_liste'),
            'url_update': 'obstetrique_web:accouchement_update',
            'url_delete': 'obstetrique_web:accouchement_delete',
            'breadcrumb': [
                ('Obstétrique', reverse('obstetrique_web:accueil')),
                ('Accouchements', reverse('obstetrique_web:accouchement_liste')),
                (self.object.patient.numero_patient, None),
            ],
        })
        return ctx


# ===========================================================================
# Création / mise à jour / suppression — Grossesse
# ===========================================================================
class GrossesseCreateView(LoginRequiredMixin, CreateView):
    model = Grossesse
    form_class = GrossesseForm
    template_name = 'obstetrique/grossesse_form.html'

    def get_initial(self):
        initial = super().get_initial()
        patient_pk = self.request.GET.get('patient')
        if patient_pk:
            initial['patient'] = patient_pk
        return initial

    def get_success_url(self):
        messages.success(self.request, 'Grossesse enregistrée.')
        return reverse_lazy('obstetrique_web:grossesse_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        obj = form.save(commit=False)
        faite, resultat = {}, {}
        for code, _label in SEROLOGIE_ITEMS:
            if self.request.POST.get(f'serologie_faite_{code}') == 'on':
                faite[code] = True
            res = self.request.POST.get(f'serologie_resultat_{code}', '').strip()
            if res:
                resultat[code] = res
        obj.serologie_faite = faite
        obj.serologie_resultat = resultat
        obj.save()
        messages.success(self.request, 'Grossesse enregistrée.')
        return redirect(self.get_success_url())

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = 'Nouvelle grossesse'
        ctx['url_retour'] = reverse('obstetrique_web:grossesse_liste')
        ctx['breadcrumb'] = [
            ('Obstétrique', reverse('obstetrique_web:accueil')),
            ('Grossesses', reverse('obstetrique_web:grossesse_liste')),
            ('Nouvelle', None),
        ]

        ctx['serologie_items'] = SEROLOGIE_ITEMS
        ctx['serologie_resultat_choices'] = SEROLOGIE_RESULTAT_CHOICES
        instance = getattr(self, 'object', None)
        ctx['serologie_faite_data'] = (instance.serologie_faite if instance else {}) or {}
        ctx['serologie_resultat_data'] = (instance.serologie_resultat if instance else {}) or {}
        
        return ctx


class GrossesseUpdateView(LoginRequiredMixin, UpdateView):
    model = Grossesse
    form_class = GrossesseForm
    template_name = 'obstetrique/grossesse_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Grossesse modifiée.')
        return reverse_lazy('obstetrique_web:grossesse_detail', kwargs={'pk': self.object.pk})
    def form_valid(self, form):
        obj = form.save(commit=False)
        faite, resultat = {}, {}
        for code, _label in SEROLOGIE_ITEMS:
            if self.request.POST.get(f'serologie_faite_{code}') == 'on':
                faite[code] = True
            res = self.request.POST.get(f'serologie_resultat_{code}', '').strip()
            if res:
                resultat[code] = res
        obj.serologie_faite = faite
        obj.serologie_resultat = resultat
        obj.save()
        messages.success(self.request, 'Grossesse enregistrée.')
        return redirect(self.get_success_url())

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        url_detail = reverse('obstetrique_web:grossesse_detail', args=[self.object.pk])
        ctx['titre'] = f'Modifier — Grossesse {self.object.patient.nom_complet}'
        ctx['url_retour'] = url_detail
        ctx['breadcrumb'] = [
            ('Obstétrique', reverse('obstetrique_web:accueil')),
            ('Grossesses', reverse('obstetrique_web:grossesse_liste')),
            (self.object.patient.numero_patient, url_detail),
            ('Modifier', None),
        ]

        ctx['serologie_items'] = SEROLOGIE_ITEMS
        ctx['serologie_resultat_choices'] = SEROLOGIE_RESULTAT_CHOICES
        instance = getattr(self, 'object', None)
        ctx['serologie_faite_data'] = (instance.serologie_faite if instance else {}) or {}
        ctx['serologie_resultat_data'] = (instance.serologie_resultat if instance else {}) or {}
        
        return ctx


class GrossesseDeleteView(LoginRequiredMixin, DeleteView):
    model = Grossesse
    template_name = 'obstetrique/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, 'Grossesse supprimée.')
        return reverse_lazy('obstetrique_web:grossesse_liste')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = f'Supprimer — Grossesse {self.object.patient.nom_complet}'
        ctx['url_retour'] = reverse('obstetrique_web:grossesse_liste')
        return ctx


# ===========================================================================
# Création / mise à jour / suppression — Accouchement
# ===========================================================================
class AccouchementCreateView(LoginRequiredMixin, CreateView):
    model = Accouchement
    form_class = AccouchementForm
    template_name = 'obstetrique/accouchement_form.html'

    def get_initial(self):
        initial = super().get_initial()
        patient_pk = self.request.GET.get('patient')
        if patient_pk:
            initial['patient'] = patient_pk
        return initial

    def get_success_url(self):
        messages.success(self.request, 'Accouchement enregistré.')
        return reverse_lazy('obstetrique_web:accouchement_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = 'Nouvel accouchement'
        ctx['url_retour'] = reverse('obstetrique_web:accouchement_liste')
        ctx['breadcrumb'] = [
            ('Obstétrique', reverse('obstetrique_web:accueil')),
            ('Accouchements', reverse('obstetrique_web:accouchement_liste')),
            ('Nouveau', None),
        ]
        return ctx


class AccouchementUpdateView(LoginRequiredMixin, UpdateView):
    model = Accouchement
    form_class = AccouchementForm
    template_name = 'obstetrique/accouchement_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Accouchement modifié.')
        return reverse_lazy('obstetrique_web:accouchement_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        url_detail = reverse('obstetrique_web:accouchement_detail', args=[self.object.pk])
        ctx['titre'] = f'Modifier — Accouchement {self.object.patient.nom_complet}'
        ctx['url_retour'] = url_detail
        ctx['breadcrumb'] = [
            ('Obstétrique', reverse('obstetrique_web:accueil')),
            ('Accouchements', reverse('obstetrique_web:accouchement_liste')),
            (self.object.patient.numero_patient, url_detail),
            ('Modifier', None),
        ]
        return ctx


class AccouchementDeleteView(LoginRequiredMixin, DeleteView):
    model = Accouchement
    template_name = 'obstetrique/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, 'Accouchement supprimé.')
        return reverse_lazy('obstetrique_web:accouchement_liste')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = f'Supprimer — Accouchement {self.object.patient.nom_complet}'
        ctx['url_retour'] = reverse('obstetrique_web:accouchement_liste')
        return ctx


# ===========================================================================
# Import / Export — helpers factorisés (répliqués du pattern patients/)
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
                return render(request, 'obstetrique/import.html', {
                    'form': form, 'rapport': rapport, 'titre': titre,
                    'url_retour': reverse(url_liste_name),
                    'colonnes_exemple': colonnes_exemple,
                    'exemple_ligne': exemple_ligne,
                    'breadcrumb': [(titre, reverse(url_liste_name)), ('Importer', None)],
                })
            except Exception as e:
                messages.error(request, f'Erreur lors de la lecture du fichier : {e}')
    else:
        form = ImportFileForm()

    return render(request, 'obstetrique/import.html', {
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
    return render(request, 'obstetrique/export.html', {
        'form': form, 'titre': f'Exporter — {modele._meta.verbose_name_plural}',
        'url_retour': reverse(url_liste_name),
        'colonnes': [nom for _, nom in colonnes],
        'breadcrumb': [(modele._meta.verbose_name_plural, reverse(url_liste_name)), ('Exporter', None)],
    })


@login_required
def grossesse_import(request):
    return _vue_import(
        request, modele=Grossesse, form_class=GrossesseImportForm, titre='Grossesses',
        url_liste_name='obstetrique_web:grossesse_liste', modele_label='Grossesse',
        config_fk=FK_CONFIG['Grossesse'],
    )


@login_required
def grossesse_export(request):
    return _vue_export(request, modele=Grossesse, modele_label='Grossesse',
                       prefixe='grossesses', url_liste_name='obstetrique_web:grossesse_liste')


@login_required
def accouchement_import(request):
    return _vue_import(
        request, modele=Accouchement, form_class=AccouchementImportForm, titre='Accouchements',
        url_liste_name='obstetrique_web:accouchement_liste', modele_label='Accouchement',
        config_fk=FK_CONFIG['Accouchement'],
    )


@login_required
def accouchement_export(request):
    return _vue_export(request, modele=Accouchement, modele_label='Accouchement',
                       prefixe='accouchements', url_liste_name='obstetrique_web:accouchement_liste')
    

