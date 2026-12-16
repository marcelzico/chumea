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
from .models import DroitAcces
from .forms import (
    DroitAccesForm, ImportFileForm, ExportForm,
    FK_CONFIG, COLONNES_IMPORT_EXPORT, ORDRE_EXPORT, exemple_ligne_pour,
)


# ===========================================================================
# Accueil
# ===========================================================================
@login_required
def accueil(request):
    return render(request, 'permissions/accueil.html', {
        'total_droits': DroitAcces.objects.count(),
        'total_autorises': DroitAcces.objects.filter(autorise=True).count(),
        'total_refuses': DroitAcces.objects.filter(autorise=False).count(),
    })


# ===========================================================================
# Mixins
# ===========================================================================
class DroitAccesListView(LoginRequiredMixin, ListView):
    model = DroitAcces
    template_name = 'permissions/liste.html'
    paginate_by = 50

    # DroitAcces n'a ni 'nom', ni 'libelle', ni 'code'.
    # On trie par la chaîne profil → module → action.
    ordering = ('profil__code', 'module__code', 'action__code')

    titre = 'Droits d\'accès'
    url_create = 'permissions_web:droit_create'
    url_update = 'permissions_web:droit_update'
    url_delete = 'permissions_web:droit_delete'
    url_detail = 'permissions_web:droit_detail'
    url_import = 'permissions_web:droit_import'
    url_export = 'permissions_web:droit_export'

    colonnes = [
        ('profil', 'Profil'),
        ('module', 'Module'),
        ('action', 'Action'),
        ('autorise', 'Autorisé'),
        ('portee', 'Portée'),
    ]

    def get_queryset(self):
        qs = DroitAcces.objects.select_related('profil', 'module', 'action')
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(
                Q(profil__code__icontains=q)
                | Q(profil__libelle__icontains=q)
                | Q(module__code__icontains=q)
                | Q(module__nom__icontains=q)
                | Q(action__code__icontains=q)
                | Q(action__nom__icontains=q)
            )
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'form_recherche': SearchForm(self.request.GET or None),
            'q': self.request.GET.get('q', ''),
            'colonnes': self.colonnes,
            'titre': self.titre,
            'url_create': self.url_create,
            'url_update': self.url_update,
            'url_delete': self.url_delete,
            'url_detail': self.url_detail,
            'url_import': self.url_import,
            'url_export': self.url_export,
            'breadcrumb': [(self.titre, None)],
        })
        return ctx


# ===========================================================================
# CRUD
# ===========================================================================
class DroitAccesCreateView(LoginRequiredMixin, CreateView):
    model = DroitAcces
    form_class = DroitAccesForm
    template_name = 'permissions/form.html'

    def get_success_url(self):
        messages.success(self.request, 'Droit d\'accès créé.')
        return reverse_lazy('permissions_web:droit_liste')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = 'Nouveau — Droit d\'accès'
        ctx['url_retour'] = reverse('permissions_web:droit_liste')
        ctx['breadcrumb'] = [
            ('Droits d\'accès', reverse('permissions_web:droit_liste')),
            ('Nouveau', None),
        ]
        return ctx


class DroitAccesUpdateView(LoginRequiredMixin, UpdateView):
    model = DroitAcces
    form_class = DroitAccesForm
    template_name = 'permissions/form.html'

    def get_success_url(self):
        messages.success(self.request, 'Droit d\'accès modifié.')
        return reverse_lazy('permissions_web:droit_liste')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = 'Modifier — Droit d\'accès'
        ctx['url_retour'] = reverse('permissions_web:droit_liste')
        ctx['breadcrumb'] = [
            ('Droits d\'accès', reverse('permissions_web:droit_liste')),
            (str(self.object), None),
        ]
        return ctx


class DroitAccesDeleteView(LoginRequiredMixin, DeleteView):
    model = DroitAcces
    template_name = 'permissions/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, 'Droit d\'accès supprimé.')
        return reverse_lazy('permissions_web:droit_liste')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = 'Supprimer — Droit d\'accès'
        ctx['url_retour'] = reverse('permissions_web:droit_liste')
        return ctx


class DroitAccesDetailView(LoginRequiredMixin, DetailView):
    model = DroitAcces
    template_name = 'permissions/detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = f'Droit — {self.object.profil.libelle} / {self.object.module.code} / {self.object.action.code}'
        ctx['url_retour'] = reverse('permissions_web:droit_liste')
        ctx['url_update'] = 'permissions_web:droit_update'
        ctx['url_delete'] = 'permissions_web:droit_delete'
        return ctx


# ===========================================================================
# Import / Export
# ===========================================================================
def _vue_import(request, *, modele, form_class, titre, url_liste_name,
                modele_label, config_fk=None):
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
                    rapport = valider_import(fichier, form_class, config_fk=config_fk)
                else:
                    rapport = executer_import(fichier, form_class, config_fk=config_fk)
                    if rapport.tous_valides:
                        messages.success(request, f'{rapport.nb_valides} ligne(s) importée(s).')
                    else:
                        messages.warning(
                            request,
                            f'{rapport.nb_valides} importée(s), {rapport.nb_invalides} en erreur.'
                        )
                return render(request, 'permissions/import.html', {
                    'form': form, 'rapport': rapport, 'titre': titre,
                    'url_retour': url_liste_name,
                    'colonnes_exemple': colonnes_exemple,
                    'exemple_ligne': exemple_ligne,
                    'breadcrumb': [(titre, url_liste_name), ('Importer', None)],
                })
            except Exception as e:
                messages.error(request, f'Erreur lors de la lecture du fichier : {e}')
    else:
        form = ImportFileForm()

    return render(request, 'permissions/import.html', {
        'form': form, 'titre': titre, 'url_retour': url_liste_name,
        'colonnes_exemple': colonnes_exemple, 'exemple_ligne': exemple_ligne,
        'breadcrumb': [(titre, url_liste_name), ('Importer', None)],
    })


def _vue_export(request, *, modele, modele_label, prefixe, url_liste_name):
    colonnes = COLONNES_IMPORT_EXPORT[modele_label]
    if request.method == 'POST':
        form = ExportForm(request.POST)
        if form.is_valid():
            fmt = form.cleaned_data['format']
            qs = modele.objects.all()
            ordre_parent = ORDRE_EXPORT.get(modele_label)
            if ordre_parent:
                qs = qs.order_by(*ordre_parent)
            else:
                qs = qs.order_by('created_at')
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

    return render(request, 'permissions/export.html', {
        'form': form,
        'titre': f'Exporter — {modele._meta.verbose_name_plural}',
        'url_retour': url_liste_name,
        'colonnes': [nom for _, nom in colonnes],
        'breadcrumb': [(modele._meta.verbose_name_plural, url_liste_name), ('Exporter', None)],
    })


@login_required
def droit_import(request):
    return _vue_import(
        request, modele=DroitAcces, form_class=DroitAccesForm,
        titre='Droits d\'accès',
        url_liste_name='permissions_web:droit_liste',
        modele_label='DroitAcces',
        config_fk=FK_CONFIG['DroitAcces'],
    )


@login_required
def droit_export(request):
    return _vue_export(
        request, modele=DroitAcces, modele_label='DroitAcces',
        prefixe='droits_acces',
        url_liste_name='permissions_web:droit_liste',
    )


