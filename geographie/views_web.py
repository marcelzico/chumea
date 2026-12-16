from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Q
from django.http import HttpResponseRedirect, HttpResponse, JsonResponse
from django.shortcuts import render, get_object_or_404
from django.urls import reverse, reverse_lazy
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView,
)

from core.forms import SearchForm
from core.imports import (valider_import, executer_import, 
    exporter_csv, exporter_xlsx, exporter_lignes)
from .models import Province, Region, District, Commune, Fokontany
from .forms import (
    ProvinceForm, RegionForm, DistrictForm, CommuneForm, FokontanyForm,
    RegionInlineFormSet, DistrictInlineFormSet,
    CommuneInlineFormSet, FokontanyInlineFormSet,
    ImportFileForm, ExportForm,
    COLONNES_IMPORT_EXPORT, ORDRE_EXPORT, exemple_ligne_pour,
        FK_CONFIG
)


# ===========================================================================
# Accueil
# ===========================================================================
@login_required
def accueil(request):
    return render(request, 'geographie/accueil.html', {
        'total_provinces': Province.objects.count(),
        'total_regions': Region.objects.count(),
        'total_districts': District.objects.count(),
        'total_communes': Commune.objects.count(),
        'total_fokontany': Fokontany.objects.count(),
    })


# ===========================================================================
# Mixins
# ===========================================================================
class GeoListView(LoginRequiredMixin, ListView):
    template_name = 'geographie/liste.html'
    paginate_by = 25
    ordering = ('nom',)
    search_fields = ('nom', 'code')
    titre = ''
    url_create = ''
    url_update = ''
    url_delete = ''
    url_detail = None
    url_import = ''
    url_export = '' 
    colonnes = []  # liste de (attribut, label) — rendu simple dans le template

    def get_queryset(self):
        qs = super().get_queryset()
        q = self.request.GET.get('q', '').strip()
        if q:
            cond = Q()
            for f in self.search_fields:
                cond |= Q(**{f'{f}__icontains': q})
            qs = qs.filter(cond)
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


class GeoCreateView(LoginRequiredMixin, CreateView):
    template_name = 'geographie/form.html'
    titre = ''

    def get_success_url(self):
        messages.success(self.request, f'{self.titre} créé(e).')
        return reverse_lazy(self.url_liste)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = getattr(self, 'titre_page', None) or f'Nouveau — {self.titre}'
        ctx['url_retour'] = self.url_liste
        ctx['breadcrumb'] = [(self.titre, reverse(self.url_liste)), ('Nouveau', None)]
        if hasattr(self, 'inline_formset_class'):
            if self.request.method == 'POST':
                ctx['inline_formset'] = self.inline_formset_class(
                    self.request.POST, instance=self.object
                )
            else:
                ctx['inline_formset'] = self.inline_formset_class(instance=self.object)
            ctx['inline_titre'] = self.inline_titre
        return ctx

    def form_valid(self, form):
        self.object = form.save()
        if hasattr(self, 'inline_formset_class'):
            fs = self.inline_formset_class(self.request.POST, instance=self.object)
            if not fs.is_valid():
                return self.render_to_response(self.get_context_data(form=form, inline_formset=fs))
            fs.save()
        return HttpResponseRedirect(self.get_success_url())


class GeoUpdateView(LoginRequiredMixin, UpdateView):
    template_name = 'geographie/form.html'
    titre = ''

    def get_success_url(self):
        messages.success(self.request, f'{self.titre} modifié(e).')
        return reverse_lazy(self.url_liste)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = f'Modifier — {self.titre}'
        ctx['url_retour'] = self.url_liste
        ctx['breadcrumb'] = [(self.titre, reverse(self.url_liste)), ('Modifier', None)]
        if hasattr(self, 'inline_formset_class'):
            if self.request.method == 'POST':
                ctx['inline_formset'] = self.inline_formset_class(
                    self.request.POST, instance=self.object
                )
            else:
                ctx['inline_formset'] = self.inline_formset_class(instance=self.object)
            ctx['inline_titre'] = self.inline_titre
        return ctx

    def form_valid(self, form):
        self.object = form.save()
        if hasattr(self, 'inline_formset_class'):
            fs = self.inline_formset_class(self.request.POST, instance=self.object)
            if not fs.is_valid():
                return self.render_to_response(self.get_context_data(form=form, inline_formset=fs))
            fs.save()
        return HttpResponseRedirect(self.get_success_url())


class GeoDeleteView(LoginRequiredMixin, DeleteView):
    template_name = 'geographie/confirm_delete.html'
    titre = ''

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = f'Supprimer — {self.titre}'
        ctx['url_retour'] = self.url_liste
        ctx['breadcrumb'] = [(self.titre, reverse(self.url_liste)), ('Supprimer', None)]
        return ctx

    def form_valid(self, form):
        nom = str(self.object)
        self.object.delete()
        messages.success(self.request, f'{self.titre} « {nom} » supprimé(e).')
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy(self.url_liste)


class GeoDetailView(LoginRequiredMixin, DetailView):
    template_name = 'geographie/detail.html'
    titre = ''
    url_liste = ''
    url_update = ''
    url_delete = ''

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': f'Détail — {self.titre}',
            'url_retour': self.url_liste,
            'url_update': self.url_update,
            'url_delete': self.url_delete,
            'breadcrumb': [
                (self.titre, reverse(self.url_liste)),
                (str(self.object), None),
            ],
        })
        return ctx


# ===========================================================================
# Provinces
# ===========================================================================
class ProvinceListView(GeoListView):
    model = Province
    titre = 'Provinces'
    url_create = 'geographie_web:province_create'
    url_update = 'geographie_web:province_update'
    url_delete = 'geographie_web:province_delete'
    url_detail = 'geographie_web:province_detail'
    url_import = 'geographie_web:province_import'
    url_export = 'geographie_web:province_export'
    colonnes = [
        ('code', 'Code'),
        ('nom', 'Nom'),
        ('regions_count', 'Régions'),
    ]

    def get_queryset(self):
        return super().get_queryset().annotate(regions_count=Count('regions'))


class ProvinceCreateView(GeoCreateView):
    model = Province
    form_class = ProvinceForm
    titre = 'Province'
    titre_page = 'Nouvelle province'    
    url_liste = 'geographie_web:province_liste'
    inline_formset_class = RegionInlineFormSet
    inline_titre = 'Régions rattachées'


class ProvinceUpdateView(ProvinceCreateView, GeoUpdateView):
    inline_formset_class = RegionInlineFormSet


class ProvinceDeleteView(GeoDeleteView):
    model = Province
    titre = 'Province'
    url_liste = 'geographie_web:province_liste'


class ProvinceDetailView(GeoDetailView):
    model = Province
    titre = 'Province'
    url_liste = 'geographie_web:province_liste'
    url_update = 'geographie_web:province_update'
    url_delete = 'geographie_web:province_delete'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['regions'] = self.object.regions.order_by('nom')
        return ctx


# ===========================================================================
# Régions
# ===========================================================================
class RegionListView(GeoListView):
    model = Region
    titre = 'Régions'
    url_create = 'geographie_web:region_create'
    url_update = 'geographie_web:region_update'
    url_delete = 'geographie_web:region_delete'
    url_detail = 'geographie_web:region_detail'
    url_import = 'geographie_web:region_import'
    url_export = 'geographie_web:region_export'
    search_fields = ('nom', 'code', 'province__nom')
    colonnes = [
        ('province', 'Province'),
        ('code', 'Code'),
        ('nom', 'Nom'),
        ('districts_count', 'Districts'),
    ]

    def get_queryset(self):
        return super().get_queryset().select_related('province').annotate(
            districts_count=Count('districts')
        )


class RegionCreateView(GeoCreateView):
    model = Region
    form_class = RegionForm
    titre = 'Région'
    titre_page = 'Nouvelle région'
    url_liste = 'geographie_web:region_liste'
    inline_formset_class = DistrictInlineFormSet
    inline_titre = 'Districts rattachés'


class RegionUpdateView(RegionCreateView, GeoUpdateView):
    pass


class RegionDeleteView(GeoDeleteView):
    model = Region
    titre = 'Région'
    url_liste = 'geographie_web:region_liste'


class RegionDetailView(GeoDetailView):
    model = Region
    titre = 'Région'
    url_liste = 'geographie_web:region_liste'
    url_update = 'geographie_web:region_update'
    url_delete = 'geographie_web:region_delete'


# ===========================================================================
# Districts
# ===========================================================================
class DistrictListView(GeoListView):
    model = District
    titre = 'Districts'
    url_create = 'geographie_web:district_create'
    url_update = 'geographie_web:district_update'
    url_delete = 'geographie_web:district_delete'
    url_import = 'geographie_web:district_import'
    url_export = 'geographie_web:district_export'
    search_fields = ('nom', 'code', 'region__nom')
    colonnes = [
        ('region', 'Région'),
        ('code', 'Code'),
        ('nom', 'Nom'),
        ('communes_count', 'Communes'),
    ]

    def get_queryset(self):
        return super().get_queryset().select_related('region').annotate(
            communes_count=Count('communes')
        )


class DistrictCreateView(GeoCreateView):
    model = District
    form_class = DistrictForm
    titre = 'District'
    titre_page = 'Nouveau district'
    url_liste = 'geographie_web:district_liste'
    inline_formset_class = CommuneInlineFormSet
    inline_titre = 'Communes rattachées'


class DistrictUpdateView(DistrictCreateView, GeoUpdateView):
    pass


class DistrictDeleteView(GeoDeleteView):
    model = District
    titre = 'District'
    url_liste = 'geographie_web:district_liste'


# ===========================================================================
# Communes
# ===========================================================================
class CommuneListView(GeoListView):
    model = Commune
    titre = 'Communes'
    url_create = 'geographie_web:commune_create'
    url_update = 'geographie_web:commune_update'
    url_delete = 'geographie_web:commune_delete'
    url_import = 'geographie_web:commune_import'
    url_export = 'geographie_web:commune_export'
    search_fields = ('nom', 'code', 'district__nom')
    colonnes = [
        ('district', 'District'),
        ('code', 'Code'),
        ('nom', 'Nom'),
        ('fokontany_count', 'Fokontany'),
    ]

    def get_queryset(self):
        return super().get_queryset().select_related('district').annotate(
            fokontany_count=Count('fokontany')
        )


class CommuneCreateView(GeoCreateView):
    model = Commune
    form_class = CommuneForm
    titre = 'Commune'
    titre_page = 'Nouvelle commune'
    url_liste = 'geographie_web:commune_liste'
    inline_formset_class = FokontanyInlineFormSet
    inline_titre = 'Fokontany rattachés'


class CommuneUpdateView(CommuneCreateView, GeoUpdateView):
    pass


class CommuneDeleteView(GeoDeleteView):
    model = Commune
    titre = 'Commune'
    url_liste = 'geographie_web:commune_liste'


# ===========================================================================
# Fokontany
# ===========================================================================
class FokontanyListView(GeoListView):
    model = Fokontany
    titre = 'Fokontany'
    url_create = 'geographie_web:fokontany_create'
    url_update = 'geographie_web:fokontany_update'
    url_delete = 'geographie_web:fokontany_delete'
    url_import = 'geographie_web:fokontany_import'
    url_export = 'geographie_web:fokontany_export'
    search_fields = ('nom', 'code', 'commune__nom')
    colonnes = [
        ('commune', 'Commune'),
        ('code', 'Code'),
        ('nom', 'Nom'),
    ]

    def get_queryset(self):
        return super().get_queryset().select_related('commune')


class FokontanyCreateView(GeoCreateView):
    model = Fokontany
    form_class = FokontanyForm
    titre = 'Fokontany'
    titre_page = 'Nouvelle Fokontany'
    url_liste = 'geographie_web:fokontany_liste'


class FokontanyUpdateView(FokontanyCreateView, GeoUpdateView):
    pass


class FokontanyDeleteView(GeoDeleteView):
    model = Fokontany
    titre = 'Fokontany'
    url_liste = 'geographie_web:fokontany_liste'


# ===========================================================================
# Import générique — vue factorisée
# ===========================================================================

def _vue_import(request, *, modele, form_class, titre, url_liste, url_import,
                url_liste_name, colonnes_exemple, config_fk=None, exemple_ligne=None):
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
                        messages.warning(request, f'{rapport.nb_valides} importée(s), {rapport.nb_invalides} en erreur. Rien n\'a été sauvegardé.')
                return render(request, 'geographie/import.html', {
                    'form': form, 'rapport': rapport, 'titre': titre,
                    'url_retour': url_liste_name, 'colonnes_exemple': colonnes_exemple,
                    'exemple_ligne': exemple_ligne,
                    'breadcrumb': [(titre, url_liste_name), ('Importer', None)],
                })
            except Exception as e:
                messages.error(request, f'Erreur lors de la lecture du fichier : {e}')
    else:
        form = ImportFileForm()

    return render(request, 'geographie/import.html', {
        'form': form, 'titre': titre, 'url_retour': url_liste_name,
        'colonnes_exemple': colonnes_exemple, 'exemple_ligne': exemple_ligne,
        'breadcrumb': [(titre, url_liste_name), ('Importer', None)],
    })


@login_required
def province_import(request):
    return _vue_import(
        request, modele=Province, form_class=ProvinceForm, titre='Provinces',
        url_liste='geographie_web:province_liste', url_import='geographie_web:province_import',
        url_liste_name='geographie_web:province_liste',
        colonnes_exemple=[nom for _, nom in COLONNES_IMPORT_EXPORT['Province']],
        exemple_ligne=exemple_ligne_pour('Province'),
        config_fk=FK_CONFIG['Province'],
    )


@login_required
def region_import(request):
    return _vue_import(
        request, modele=Region, form_class=RegionForm, titre='Régions',
        url_liste='geographie_web:region_liste', url_import='geographie_web:region_import',
        url_liste_name='geographie_web:region_liste',
        colonnes_exemple=[nom for _, nom in COLONNES_IMPORT_EXPORT['Region']],
        exemple_ligne=exemple_ligne_pour('Region'),
        config_fk=FK_CONFIG['Region'],
    )


@login_required
def district_import(request):
    return _vue_import(
        request, modele=District, form_class=DistrictForm, titre='Districts',
        url_liste='geographie_web:district_liste', url_import='geographie_web:district_import',
        url_liste_name='geographie_web:district_liste',
        colonnes_exemple=[nom for _, nom in COLONNES_IMPORT_EXPORT['District']],
        exemple_ligne=exemple_ligne_pour('District'),
        config_fk=FK_CONFIG['District'],
    )


@login_required
def commune_import(request):
    return _vue_import(
        request, modele=Commune, form_class=CommuneForm, titre='Communes',
        url_liste='geographie_web:commune_liste', url_import='geographie_web:commune_import',
        url_liste_name='geographie_web:commune_liste',
        colonnes_exemple=[nom for _, nom in COLONNES_IMPORT_EXPORT['Commune']],
        exemple_ligne=exemple_ligne_pour('Commune'),
        config_fk=FK_CONFIG['Commune'],
    )


@login_required
def fokontany_import(request):
    return _vue_import(
        request, modele=Fokontany, form_class=FokontanyForm, titre='Fokontany',
        url_liste='geographie_web:fokontany_liste', url_import='geographie_web:fokontany_import',
        url_liste_name='geographie_web:fokontany_liste',
        colonnes_exemple=[nom for _, nom in COLONNES_IMPORT_EXPORT['Fokontany']],
        exemple_ligne=exemple_ligne_pour('Fokontany'),
        config_fk=FK_CONFIG['Fokontany'],
    )


# ===========================================================================
# Export CSV / XLSX
# ===========================================================================

def _vue_export(request, *, modele, modele_label, prefixe, url_liste_name):
    """
    Vue d'export factorisée. Lit les colonnes depuis COLONNES_IMPORT_EXPORT
    pour garantir l'alignement avec l'import.
    """
    colonnes = COLONNES_IMPORT_EXPORT[modele_label]
    ordre_parent = ORDRE_EXPORT.get(modele_label)

    if request.method == 'POST':
        form = ExportForm(request.POST)
        if form.is_valid():
            fmt = form.cleaned_data['format']
            qs = modele.objects.all()
            if ordre_parent:
                qs = qs.order_by(ordre_parent, 'nom')
            else:
                qs = qs.order_by('nom')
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

    return render(request, 'geographie/export.html', {
        'form': form,
        'titre': f'Exporter — {modele._meta.verbose_name_plural}',
        'url_retour': url_liste_name,
        'colonnes': [nom for _, nom in colonnes],
        'breadcrumb': [(modele._meta.verbose_name_plural, url_liste_name), ('Exporter', None)],
    })


@login_required
def province_export(request):
    return _vue_export(request, modele=Province, modele_label='Province',
                       prefixe='provinces', url_liste_name='geographie_web:province_liste')


@login_required
def region_export(request):
    return _vue_export(request, modele=Region, modele_label='Region',
                       prefixe='regions', url_liste_name='geographie_web:region_liste')


@login_required
def district_export(request):
    return _vue_export(request, modele=District, modele_label='District',
                       prefixe='districts', url_liste_name='geographie_web:district_liste')


@login_required
def commune_export(request):
    return _vue_export(request, modele=Commune, modele_label='Commune',
                       prefixe='communes', url_liste_name='geographie_web:commune_liste')


@login_required
def fokontany_export(request):
    return _vue_export(request, modele=Fokontany, modele_label='Fokontany',
                       prefixe='fokontany', url_liste_name='geographie_web:fokontany_liste')
    
    


@login_required
def api_regions(request):
    """GET /geographie/api/regions/?province=<uuid> → [{id, code, nom}, ...]"""
    province_id = request.GET.get('province')
    qs = Region.objects.all().order_by('nom')
    if province_id:
        qs = qs.filter(province_id=province_id)
    return JsonResponse({'results': [{'id': str(r.pk), 'code': r.code, 'nom': r.nom} for r in qs]})


@login_required
def api_districts(request):
    region_id = request.GET.get('region')
    qs = District.objects.all().order_by('nom')
    if region_id:
        qs = qs.filter(region_id=region_id)
    return JsonResponse({'results': [{'id': str(d.pk), 'code': d.code, 'nom': d.nom} for d in qs]})


@login_required
def api_communes(request):
    district_id = request.GET.get('district')
    qs = Commune.objects.all().order_by('nom')
    if district_id:
        qs = qs.filter(district_id=district_id)
    return JsonResponse({'results': [{'id': str(c.pk), 'code': c.code, 'nom': c.nom} for c in qs]})


@login_required
def api_fokontany(request):
    commune_id = request.GET.get('commune')
    qs = Fokontany.objects.all().order_by('nom')
    if commune_id:
        qs = qs.filter(commune_id=commune_id)
    return JsonResponse({'results': [{'id': str(f.pk), 'code': f.code, 'nom': f.nom} for f in qs]})


