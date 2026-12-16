from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import redirect, render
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
from .models import Social
from .forms import (
    SocialForm, SocialImportForm,
    ImportFileForm, ExportForm,
    FK_CONFIG, COLONNES_IMPORT_EXPORT, ORDRE_EXPORT, exemple_ligne_pour,
)


# ===========================================================================
# Accueil
# ===========================================================================
@login_required
def accueil(request):
    return render(request, 'social/accueil.html', {
        'titre': 'Social',
        'total_fiches': Social.objects.count(),
        'total_patients_sans_fiche': (
            Patient.objects.filter(fiche_sociale__isnull=True).count()
        ),
        'breadcrumb': [('Social', None)],
    })


# ===========================================================================
# Aide : accès à la fiche sociale d'un patient (OneToOne)
# ===========================================================================
@login_required
def par_patient(request, pk):
    """Redirige vers la fiche sociale du patient ou la création si absente."""
    patient = Patient.objects.filter(pk=pk).first()
    if not patient:
        messages.error(request, 'Patient introuvable.')
        return redirect('social_web:liste')
    fiche = Social.objects.filter(patient=patient).first()
    if fiche:
        return redirect('social_web:detail', pk=fiche.pk)
    return redirect(f"{reverse('social_web:create')}?patient={patient.pk}")


# ===========================================================================
# Liste
# ===========================================================================
class SocialListView(LoginRequiredMixin, ListView):
    model = Social
    template_name = 'social/liste.html'
    paginate_by = 25
    ordering = ('-created_at',)

    def get_queryset(self):
        qs = Social.objects.select_related('patient')
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(
                Q(patient__numero_patient__icontains=q)
                | Q(patient__nom__icontains=q)
                | Q(patient__prenom__icontains=q)
                | Q(nom_mere__icontains=q)
                | Q(nom_pere__icontains=q)
            )
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'form_recherche': SearchForm(self.request.GET or None),
            'q': self.request.GET.get('q', ''),
            'titre': 'Fiches sociales',
            'url_create': 'social_web:create',
            'url_update': 'social_web:update',
            'url_delete': 'social_web:delete',
            'url_detail': 'social_web:detail',
            'url_import': 'social_web:import',
            'url_export': 'social_web:export',
            'breadcrumb': [('Social', reverse('social_web:accueil')), ('Fiches', None)],
        })
        return ctx


# ===========================================================================
# Détail
# ===========================================================================
class SocialDetailView(LoginRequiredMixin, DetailView):
    model = Social
    template_name = 'social/detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': f'Fiche sociale — {self.object.patient.nom_complet}',
            'url_retour': reverse('social_web:liste'),
            'url_update': 'social_web:update',
            'url_delete': 'social_web:delete',
            'breadcrumb': [
                ('Social', reverse('social_web:accueil')),
                ('Fiches', reverse('social_web:liste')),
                (self.object.patient.numero_patient, None),
            ],
        })
        return ctx


# ===========================================================================
# Création
# ===========================================================================
class SocialCreateView(LoginRequiredMixin, CreateView):
    model = Social
    form_class = SocialForm
    template_name = 'social/formulaire.html'

    def get_initial(self):
        initial = super().get_initial()
        patient_pk = self.request.GET.get('patient')
        if patient_pk:
            initial['patient'] = patient_pk
        return initial

    def get_success_url(self):
        messages.success(self.request, 'Fiche sociale créée.')
        return reverse_lazy('social_web:detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = 'Nouvelle fiche sociale'
        ctx['url_retour'] = reverse('social_web:liste')
        ctx['breadcrumb'] = [
            ('Social', reverse('social_web:accueil')),
            ('Fiches', reverse('social_web:liste')),
            ('Nouvelle', None),
        ]
        return ctx


# ===========================================================================
# Mise à jour
# ===========================================================================
class SocialUpdateView(LoginRequiredMixin, UpdateView):
    model = Social
    form_class = SocialForm
    template_name = 'social/formulaire.html' 

    def get_success_url(self):
        messages.success(self.request, 'Fiche sociale modifiée.')
        return reverse_lazy('social_web:detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        url_detail = reverse('social_web:detail', args=[self.object.pk])
        ctx['titre'] = f'Modifier — Fiche sociale {self.object.patient.nom_complet}'
        ctx['url_retour'] = url_detail
        ctx['breadcrumb'] = [
            ('Social', reverse('social_web:accueil')),
            ('Fiches', reverse('social_web:liste')),
            (self.object.patient.numero_patient, url_detail),
            ('Modifier', None),
        ]
        return ctx


# ===========================================================================
# Suppression
# ===========================================================================
class SocialDeleteView(LoginRequiredMixin, DeleteView):
    model = Social
    template_name = 'social/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, 'Fiche sociale supprimée.')
        return reverse_lazy('social_web:liste')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = f'Supprimer — Fiche sociale {self.object.patient.nom_complet}'
        ctx['url_retour'] = reverse('social_web:liste')
        return ctx


# ===========================================================================
# Import / Export — helpers factorisés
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
                return render(request, 'social/import.html', {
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

    return render(request, 'social/import.html', {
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
    return render(request, 'social/export.html', {
        'form': form, 'titre': f'Exporter — {modele._meta.verbose_name_plural}',
        'url_retour': reverse(url_liste_name),
        'colonnes': [nom for _, nom in colonnes],
        'breadcrumb': [(modele._meta.verbose_name_plural, reverse(url_liste_name)), ('Exporter', None)],
    })


@login_required
def social_import(request):
    return _vue_import(
        request, modele=Social, form_class=SocialImportForm, titre='Fiches sociales',
        url_liste_name='social_web:liste', modele_label='Social',
        config_fk=FK_CONFIG['Social'],
    )


@login_required
def social_export(request):
    return _vue_export(request, modele=Social, modele_label='Social',
                       prefixe='fiches_sociales', url_liste_name='social_web:liste')
    
