from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Q
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse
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
from .models import (
    Hopital, Service, Chambre, Materiel, NiveauPriorite,
    StatutLit, Module, Action,
)
from .forms import (
    HopitalForm, ServiceForm, ChambreForm, MaterielForm,
    NiveauPrioriteForm, StatutLitForm, 
    ModuleForm, ActionForm,
    ServiceInlineFormSet, ChambreInlineFormSet,
    FK_CONFIG, COLONNES_IMPORT_EXPORT, ORDRE_EXPORT, exemple_ligne_pour,
    ImportFileForm, ExportForm,
)


# ===========================================================================
# Accueil
# ===========================================================================
@login_required
def accueil(request):
    return render(request, 'referentiels/accueil.html', {
        'total_hopitaux': Hopital.objects.count(),
        'total_services': Service.objects.count(),
        'total_chambres': Chambre.objects.count(),
        'total_materiels': Materiel.objects.count(),
        'total_niveaux': NiveauPriorite.objects.count(),
        'total_statuts': StatutLit.objects.count(),
        'total_modules': Module.objects.count(),
        'total_actions': Action.objects.count(),
    })


# ===========================================================================
# API cascading (Hopital → Service → Chambre)
# ===========================================================================
@login_required
def api_services(request):
    hopital_id = request.GET.get('hopital')
    qs = Service.objects.all().order_by('nom')
    if hopital_id:
        qs = qs.filter(hopital_id=hopital_id)
    return JsonResponse({'results': [{'id': str(s.pk), 'code': s.code, 'nom': s.nom} for s in qs]})


@login_required
def api_chambres(request):
    service_id = request.GET.get('service')
    qs = Chambre.objects.all().order_by('numero')
    if service_id:
        qs = qs.filter(service_id=service_id)
    return JsonResponse({'results': [{'id': str(c.pk), 'code': c.numero, 'nom': f'Chambre {c.numero}'} for c in qs]})


# ===========================================================================
# Mixins
# ===========================================================================
class RefListView(LoginRequiredMixin, ListView):
    template_name = 'referentiels/liste.html'
    paginate_by = 25
    ordering = None
    search_fields = ('nom', 'code')
    titre = ''
    url_create = ''
    url_update = ''
    url_delete = ''
    url_detail = None
    url_import = ''
    url_export = ''
    colonnes = []  # [(attribut, label), ...]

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
    
    def get_ordering(self):
        """Si `ordering` n'est pas défini explicitement, choisit un champ
        existant du modèle : 'nom' > 'libelle' > 'code'."""
        if self.ordering:
            return self.ordering
        champs = {f.name for f in self.model._meta.fields}
        for candidat in ('nom', 'libelle', 'code'):
            if candidat in champs:
                return (candidat,)
        return ()



class RefCreateView(LoginRequiredMixin, CreateView):
    template_name = 'referentiels/form.html'
    titre = ''
    url_liste = ''

    def get_success_url(self):
        messages.success(self.request, f'{self.titre} créé(e).')
        return reverse_lazy(self.url_liste)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = f'Nouveau — {self.titre}'
        ctx['url_retour'] = self.url_liste
        ctx['breadcrumb'] = [(self.titre, reverse(self.url_liste)), ('Nouveau', None)]
        if hasattr(self, 'inline_formset_class'):
            ctx['inline_formset'] = self.inline_formset_class(
                self.request.POST if self.request.method == 'POST' else None,
                instance=getattr(self, 'object', None),
            )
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


class RefUpdateView(RefCreateView, UpdateView):
    pass


class RefDeleteView(LoginRequiredMixin, DeleteView):
    template_name = 'referentiels/confirm_delete.html'
    titre = ''
    url_liste = ''

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = f'Supprimer — {self.titre}'
        ctx['url_retour'] = self.url_liste
        return ctx

    def form_valid(self, form):
        nom = str(self.object)
        self.object.delete()
        messages.success(self.request, f'{self.titre} « {nom} » supprimé(e).')
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy(self.url_liste)


class RefDetailView(LoginRequiredMixin, DetailView):
    template_name = 'referentiels/detail.html'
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
            'breadcrumb': [(self.titre, reverse(self.url_liste)), (str(self.object), None)],
        })
        return ctx


# ===========================================================================
# Hopitaux
# ===========================================================================
class HopitalListView(RefListView):
    model = Hopital
    titre = 'Hôpitaux'
    url_create = 'referentiels_web:hopital_create'
    url_update = 'referentiels_web:hopital_update'
    url_delete = 'referentiels_web:hopital_delete'
    url_detail = 'referentiels_web:hopital_detail'
    url_import = 'referentiels_web:hopital_import'
    url_export = 'referentiels_web:hopital_export'
    search_fields = ('nom', 'code', 'adresse')
    colonnes = [
        ('code', 'Code'),
        ('nom', 'Nom'),
        ('telephone', 'Téléphone'),
        ('services_count', 'Services'),
    ]

    def get_queryset(self):
        return super().get_queryset().annotate(services_count=Count('services'))


class HopitalCreateView(RefCreateView):
    model = Hopital
    form_class = HopitalForm
    titre = 'Hôpital'
    url_liste = 'referentiels_web:hopital_liste'
    inline_formset_class = ServiceInlineFormSet
    inline_titre = 'Services rattachés'


class HopitalUpdateView(HopitalCreateView, RefUpdateView):
    pass


class HopitalDeleteView(RefDeleteView):
    model = Hopital
    titre = 'Hôpital'
    url_liste = 'referentiels_web:hopital_liste'


class HopitalDetailView(RefDetailView):
    model = Hopital
    titre = 'Hôpital'
    url_liste = 'referentiels_web:hopital_liste'
    url_update = 'referentiels_web:hopital_update'
    url_delete = 'referentiels_web:hopital_delete'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['services'] = self.object.services.order_by('nom')
        return ctx


# ===========================================================================
# Services
# ===========================================================================
class ServiceListView(RefListView):
    model = Service
    titre = 'Services'
    url_create = 'referentiels_web:service_create'
    url_update = 'referentiels_web:service_update'
    url_delete = 'referentiels_web:service_delete'
    url_detail = 'referentiels_web:service_detail'
    url_import = 'referentiels_web:service_import'
    url_export = 'referentiels_web:service_export'
    search_fields = ('nom', 'code', 'hopital__nom')
    colonnes = [
        ('hopital', 'Hôpital'),
        ('code', 'Code'),
        ('nom', 'Nom'),
        ('chambres_count', 'Chambres'),
    ]

    def get_queryset(self):
        return super().get_queryset().select_related('hopital').annotate(
            chambres_count=Count('chambres')
        )


class ServiceCreateView(RefCreateView):
    model = Service
    form_class = ServiceForm
    titre = 'Service'
    url_liste = 'referentiels_web:service_liste'
    inline_formset_class = ChambreInlineFormSet
    inline_titre = 'Chambres rattachées'


class ServiceUpdateView(ServiceCreateView, RefUpdateView):
    pass


class ServiceDeleteView(RefDeleteView):
    model = Service
    titre = 'Service'
    url_liste = 'referentiels_web:service_liste'


class ServiceDetailView(RefDetailView):
    model = Service
    titre = 'Service'
    url_liste = 'referentiels_web:service_liste'
    url_update = 'referentiels_web:service_update'
    url_delete = 'referentiels_web:service_delete'


# ===========================================================================
# Chambres
# ===========================================================================
class ChambreListView(RefListView):
    model = Chambre
    titre = 'Chambres'
    url_create = 'referentiels_web:chambre_create'
    url_update = 'referentiels_web:chambre_update'
    url_delete = 'referentiels_web:chambre_delete'
    url_import = 'referentiels_web:chambre_import'
    url_export = 'referentiels_web:chambre_export'
    search_fields = ('numero', 'service__nom')
    ordering = ('service__nom', 'numero')
    colonnes = [
        ('service', 'Service'),
        ('numero', 'Numéro'),
        ('etage', 'Étage'),
        ('capacite', 'Capacité'),
    ]

    def get_queryset(self):
        return super().get_queryset().select_related('service')


class ChambreCreateView(RefCreateView):
    model = Chambre
    form_class = ChambreForm
    titre = 'Chambre'
    url_liste = 'referentiels_web:chambre_liste'


class ChambreUpdateView(ChambreCreateView, RefUpdateView):
    pass


class ChambreDeleteView(RefDeleteView):
    model = Chambre
    titre = 'Chambre'
    url_liste = 'referentiels_web:chambre_liste'


# ===========================================================================
# Materiel
# ===========================================================================
class MaterielListView(RefListView):
    model = Materiel
    titre = 'Matériels'
    url_create = 'referentiels_web:materiel_create'
    url_update = 'referentiels_web:materiel_update'
    url_delete = 'referentiels_web:materiel_delete'
    url_import = 'referentiels_web:materiel_import'
    url_export = 'referentiels_web:materiel_export'
    search_fields = ('nom', 'code', 'description')
    colonnes = [
        ('code', 'Code'),
        ('nom', 'Nom'),
        ('quantite', 'Quantité'),
    ]


class MaterielCreateView(RefCreateView):
    model = Materiel
    form_class = MaterielForm
    titre = 'Matériel'
    url_liste = 'referentiels_web:materiel_liste'


class MaterielUpdateView(MaterielCreateView, RefUpdateView):
    pass


class MaterielDeleteView(RefDeleteView):
    model = Materiel
    titre = 'Matériel'
    url_liste = 'referentiels_web:materiel_liste'


# ===========================================================================
# NiveauPriorite
# ===========================================================================
class NiveauPrioriteListView(RefListView):
    model = NiveauPriorite
    titre = 'Niveaux de priorité'
    url_create = 'referentiels_web:niveau_create'
    url_update = 'referentiels_web:niveau_update'
    url_delete = 'referentiels_web:niveau_delete'
    url_import = 'referentiels_web:niveau_import'
    url_export = 'referentiels_web:niveau_export'
    search_fields = ('code', 'libelle')
    ordering = ('niveau',)
    colonnes = [
        ('code', 'Code'),
        ('libelle', 'Libellé'),
        ('niveau', 'Niveau'),
        ('couleur', 'Couleur'),
    ]


class NiveauCreateView(RefCreateView):
    model = NiveauPriorite
    form_class = NiveauPrioriteForm
    titre = 'Niveau de priorité'
    url_liste = 'referentiels_web:niveau_liste'


class NiveauUpdateView(NiveauCreateView, RefUpdateView):
    pass


class NiveauDeleteView(RefDeleteView):
    model = NiveauPriorite
    titre = 'Niveau de priorité'
    url_liste = 'referentiels_web:niveau_liste'


# ===========================================================================
# StatutLit
# ===========================================================================
class StatutLitListView(RefListView):
    model = StatutLit
    titre = 'Statuts de lit'
    url_create = 'referentiels_web:statut_create'
    url_update = 'referentiels_web:statut_update'
    url_delete = 'referentiels_web:statut_delete'
    url_import = 'referentiels_web:statut_import'
    url_export = 'referentiels_web:statut_export'
    search_fields = ('code', 'libelle')
    ordering = ('libelle',) 
    colonnes = [
        ('code', 'Code'),
        ('libelle', 'Libellé'),
        ('statut', 'Statut'),
    ]


class StatutCreateView(RefCreateView):
    model = StatutLit
    form_class = StatutLitForm
    titre = 'Statut de lit'
    url_liste = 'referentiels_web:statut_liste'


class StatutUpdateView(StatutCreateView, RefUpdateView):
    pass


class StatutDeleteView(RefDeleteView):
    model = StatutLit
    titre = 'Statut de lit'
    url_liste = 'referentiels_web:statut_liste'


# ===========================================================================
# Module
# ===========================================================================
class ModuleListView(RefListView):
    model = Module
    titre = 'Modules'
    url_create = 'referentiels_web:module_create'
    url_update = 'referentiels_web:module_update'
    url_delete = 'referentiels_web:module_delete'
    url_import = 'referentiels_web:module_import'
    url_export = 'referentiels_web:module_export'
    search_fields = ('code', 'nom', 'description')
    colonnes = [
        ('code', 'Code'),
        ('nom', 'Nom'),
        ('actif', 'Actif'),
    ]


class ModuleCreateView(RefCreateView):
    model = Module
    form_class = ModuleForm
    titre = 'Module'
    url_liste = 'referentiels_web:module_liste'


class ModuleUpdateView(ModuleCreateView, RefUpdateView):
    pass


class ModuleDeleteView(RefDeleteView):
    model = Module
    titre = 'Module'
    url_liste = 'referentiels_web:module_liste'


# ===========================================================================
# Action
# ===========================================================================
class ActionListView(RefListView):
    model = Action
    titre = 'Actions'
    url_create = 'referentiels_web:action_create'
    url_update = 'referentiels_web:action_update'
    url_delete = 'referentiels_web:action_delete'
    url_import = 'referentiels_web:action_import'
    url_export = 'referentiels_web:action_export'
    search_fields = ('code', 'nom', 'description')
    colonnes = [
        ('code', 'Code'),
        ('nom', 'Nom'),
    ]


class ActionCreateView(RefCreateView):
    model = Action
    form_class = ActionForm
    titre = 'Action'
    url_liste = 'referentiels_web:action_liste'


class ActionUpdateView(ActionCreateView, RefUpdateView):
    pass


class ActionDeleteView(RefDeleteView):
    model = Action
    titre = 'Action'
    url_liste = 'referentiels_web:action_liste'


# ===========================================================================
# Import / Export génériques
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
                        messages.warning(request, f'{rapport.nb_valides} importée(s), {rapport.nb_invalides} en erreur.')
                return render(request, 'referentiels/import.html', {
                    'form': form, 'rapport': rapport, 'titre': titre,
                    'url_retour': url_liste_name, 'colonnes_exemple': colonnes_exemple,
                    'exemple_ligne': exemple_ligne,
                    'breadcrumb': [(titre, url_liste_name), ('Importer', None)],
                })
            except Exception as e:
                messages.error(request, f'Erreur lors de la lecture du fichier : {e}')
    else:
        form = ImportFileForm()

    return render(request, 'referentiels/import.html', {
        'form': form, 'titre': titre, 'url_retour': url_liste_name,
        'colonnes_exemple': colonnes_exemple, 'exemple_ligne': exemple_ligne,
        'breadcrumb': [(titre, url_liste_name), ('Importer', None)],
    })


def _vue_export(request, *, modele, modele_label, prefixe, url_liste_name):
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

    return render(request, 'referentiels/export.html', {
        'form': form,
        'titre': f'Exporter — {modele._meta.verbose_name_plural}',
        'url_retour': url_liste_name,
        'colonnes': [nom for _, nom in colonnes],
        'breadcrumb': [(modele._meta.verbose_name_plural, url_liste_name), ('Exporter', None)],
    })


# Wrappers import
@login_required
def hopital_import(request):
    return _vue_import(request, modele=Hopital, form_class=HopitalForm, titre='Hôpitaux',
                       url_liste_name='referentiels_web:hopital_liste', modele_label='Hopital')

@login_required
def service_import(request):
    return _vue_import(request, modele=Service, form_class=ServiceForm, titre='Services',
                       url_liste_name='referentiels_web:service_liste', modele_label='Service',
                       config_fk=FK_CONFIG['Service'])

@login_required
def chambre_import(request):
    return _vue_import(request, modele=Chambre, form_class=ChambreForm, titre='Chambres',
                       url_liste_name='referentiels_web:chambre_liste', modele_label='Chambre',
                       config_fk=FK_CONFIG['Chambre'])

@login_required
def materiel_import(request):
    return _vue_import(request, modele=Materiel, form_class=MaterielForm, titre='Matériels',
                       url_liste_name='referentiels_web:materiel_liste', modele_label='Materiel')

@login_required
def niveau_import(request):
    return _vue_import(request, modele=NiveauPriorite, form_class=NiveauPrioriteForm, titre='Niveaux de priorité',
                       url_liste_name='referentiels_web:niveau_liste', modele_label='NiveauPriorite')

@login_required
def statut_import(request):
    return _vue_import(request, modele=StatutLit, form_class=StatutLitForm, titre='Statuts de lit',
                       url_liste_name='referentiels_web:statut_liste', modele_label='StatutLit')

@login_required
def module_import(request):
    return _vue_import(request, modele=Module, form_class=ModuleForm, titre='Modules',
                       url_liste_name='referentiels_web:module_liste', modele_label='Module')

@login_required
def action_import(request):
    return _vue_import(request, modele=Action, form_class=ActionForm, titre='Actions',
                       url_liste_name='referentiels_web:action_liste', modele_label='Action')


# Wrappers export
@login_required
def hopital_export(request):
    return _vue_export(request, modele=Hopital, modele_label='Hopital',
                       prefixe='hopitaux', url_liste_name='referentiels_web:hopital_liste')

@login_required
def service_export(request):
    return _vue_export(request, modele=Service, modele_label='Service',
                       prefixe='services', url_liste_name='referentiels_web:service_liste')

@login_required
def chambre_export(request):
    return _vue_export(request, modele=Chambre, modele_label='Chambre',
                       prefixe='chambres', url_liste_name='referentiels_web:chambre_liste')

@login_required
def materiel_export(request):
    return _vue_export(request, modele=Materiel, modele_label='Materiel',
                       prefixe='materiels', url_liste_name='referentiels_web:materiel_liste')

@login_required
def niveau_export(request):
    return _vue_export(request, modele=NiveauPriorite, modele_label='NiveauPriorite',
                       prefixe='niveaux_priorite', url_liste_name='referentiels_web:niveau_liste')

@login_required
def statut_export(request):
    return _vue_export(request, modele=StatutLit, modele_label='StatutLit',
                       prefixe='statuts_lit', url_liste_name='referentiels_web:statut_liste')

@login_required
def module_export(request):
    return _vue_export(request, modele=Module, modele_label='Module',
                       prefixe='modules', url_liste_name='referentiels_web:module_liste')

@login_required
def action_export(request):
    return _vue_export(request, modele=Action, modele_label='Action',
                       prefixe='actions', url_liste_name='referentiels_web:action_liste')
    

