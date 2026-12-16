"""Vues web (templates Bootstrap 5) pour le module M05."""
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.db.models import Q
from django.urls import reverse, reverse_lazy
from django.views.generic import (
    CreateView, DeleteView, DetailView, ListView, UpdateView, TemplateView,
)

from core.forms import SearchForm
from core.imports import (
    executer_import, exporter_csv, exporter_lignes, exporter_xlsx,
    valider_import,
)
from patients.models import Patient

from .forms import (
    AntecedentMedicalForm, AntecedentChirurgicalForm,
    AntecedentFamilialForm, MaladieChroniqueForm, AllergieForm,
)
from .imports import (
    COLONNES_IMPORT_EXPORT, FK_CONFIG, ORDRE_EXPORT,
    exemple_ligne_pour,
    AntecedentMedicalImportForm, AntecedentChirurgicalImportForm,
    AntecedentFamilialImportForm, MaladieChroniqueImportForm, AllergieImportForm,
)
from .models import (
    AntecedentMedical, AntecedentChirurgical,
    AntecedentFamilial, MaladieChronique, Allergie,
)
from .imports import exporter_lignes_antecedents  


# ---------------------------------------------------------------------------
# Registre : config par modèle (utilisé par les vues génériques)
# ---------------------------------------------------------------------------
REGISTRE = {
    'medical': {
        'label': 'medical',
        'modele': AntecedentMedical,
        'form': AntecedentMedicalForm,
        'import_form': AntecedentMedicalImportForm,
        'nom_modele': 'AntecedentMedical',
        'titre': 'Antécédent médical',
        'titre_pluriel': 'Antécédents médicaux',
    },
    'chirurgical': {
        'label': 'chirurgical',
        'modele': AntecedentChirurgical,
        'form': AntecedentChirurgicalForm,
        'import_form': AntecedentChirurgicalImportForm,
        'nom_modele': 'AntecedentChirurgical',
        'titre': 'Antécédent chirurgical',
        'titre_pluriel': 'Antécédents chirurgicaux',
    },
    'familial': {
        'label': 'familial',
        'modele': AntecedentFamilial,
        'form': AntecedentFamilialForm,
        'import_form': AntecedentFamilialImportForm,
        'nom_modele': 'AntecedentFamilial',
        'titre': 'Antécédent familial',
        'titre_pluriel': 'Antécédents familiaux',
    },
    'maladie-chronique': {
        'label': 'maladie-chronique',
        'modele': MaladieChronique,
        'form': MaladieChroniqueForm,
        'import_form': MaladieChroniqueImportForm,
        'nom_modele': 'MaladieChronique',
        'titre': 'Maladie chronique',
        'titre_pluriel': 'Maladies chroniques',
    },
    'allergie': {
        'label': 'allergie',
        'modele': Allergie,
        'form': AllergieForm,
        'import_form': AllergieImportForm,
        'nom_modele': 'Allergie',
        'titre': 'Allergie',
        'titre_pluriel': 'Allergies',
    },
}


# ---------------------------------------------------------------------------
# Accueil
# ---------------------------------------------------------------------------
class AccueilView(LoginRequiredMixin, TemplateView):
    template_name = 'antecedents/accueil.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre_page'] = "Module M05 — Antécédents"
        ctx['breadcrumb'] = [('Accueil', reverse('antecedents_web:accueil'))]
        ctx['stats'] = {
            'medical': AntecedentMedical.objects.count(),
            'chirurgical': AntecedentChirurgical.objects.count(),
            'familial': AntecedentFamilial.objects.count(),
            'maladie_chronique': MaladieChronique.objects.count(),
            'allergie': Allergie.objects.count(),
        }
        return ctx


accueil = AccueilView.as_view()


# ---------------------------------------------------------------------------
# Vues génériques par modèle (liste, détail, create, update, delete)
# ---------------------------------------------------------------------------

def _liste(request, cle):
    cfg = REGISTRE[cle]
    prefixe = cle.replace('-', '_')      # ← AJOUT
    qs = cfg['modele'].objects.select_related('patient').all()
    search = SearchForm(request.GET or None)
    q = (request.GET.get('q') or '').strip()
    if q:
        qs = qs.filter(
            Q(patient__numero_patient__icontains=q)
            | Q(patient__nom__icontains=q)
            | Q(patient__prenom__icontains=q)
        )
        if cle == 'medical':
            qs = qs | cfg['modele'].objects.filter(contexte__icontains=q)
        elif cle == 'chirurgical':
            qs = qs | cfg['modele'].objects.filter(
                Q(indication__icontains=q) | Q(contexte__icontains=q)
            )
        elif cle == 'allergie':
            qs = qs | cfg['modele'].objects.filter(allergene__icontains=q)
        elif cle == 'maladie-chronique':
            qs = qs | cfg['modele'].objects.filter(pathologie__icontains=q)

    ctx = {
        'titre_page': cfg['titre_pluriel'],
        'breadcrumb': [
            ('Accueil', reverse('antecedents_web:accueil')),
            (cfg['titre_pluriel'], None),
        ],
        'cfg': cfg,
        'objets': qs,
        'search': search,
        # ↓↓↓ noms d'URL normalisés (underscore)
        'url_create': f"antecedents_web:{prefixe}_create",
        'url_import': f"antecedents_web:{prefixe}_import",
        'url_export': f"antecedents_web:{prefixe}_export",
        'url_detail': f"antecedents_web:{prefixe}_detail",
        'url_update': f"antecedents_web:{prefixe}_update",
        'url_delete': f"antecedents_web:{prefixe}_delete",
    }
    return render(request, 'antecedents/liste.html', ctx)


def _detail(request, cle, pk):
    cfg = REGISTRE[cle]
    prefixe = cle.replace('-', '_')          # ← AJOUT
    obj = cfg['modele'].objects.select_related('patient').get(pk=pk)
    ctx = {
        'titre_page': f"{cfg['titre']} — {obj.patient.numero_patient}",
        'breadcrumb': [
            ('Accueil', reverse('antecedents_web:accueil')),
            (cfg['titre_pluriel'], reverse(f"antecedents_web:{prefixe}_liste")),
            (str(obj), None),
        ],
        'cfg': cfg,
        'objet': obj,
        'url_retour': reverse(f"antecedents_web:{prefixe}_liste"),
        'url_update': f"antecedents_web:{prefixe}_update",
        'url_delete': f"antecedents_web:{prefixe}_delete",
    }
    return render(request, 'antecedents/detail.html', ctx)


def _create(request, cle):
    cfg = REGISTRE[cle]
    prefixe = cle.replace('-', '_')          # ← AJOUT
    if request.method == 'POST':
        form = cfg['form'](request.POST)
        if form.is_valid():
            obj = form.save(commit=False)
            if hasattr(obj, 'cree_par') and not obj.cree_par_id:
                obj.cree_par = request.user
            obj.save()
            messages.success(request, f"{cfg['titre']} créé.")
            return redirect(f"antecedents_web:{prefixe}_liste")
    else:
        patient_id = request.GET.get('patient')
        initial = {}
        if patient_id:
            try:
                initial['patient'] = Patient.objects.get(pk=patient_id)
            except Patient.DoesNotExist:
                pass
        form = cfg['form'](initial=initial)
    ctx = {
        'titre_page': f"Nouveau — {cfg['titre']}",
        'breadcrumb': [
            ('Accueil', reverse('antecedents_web:accueil')),
            (cfg['titre_pluriel'], reverse(f"antecedents_web:{prefixe}_liste")),
            ('Nouveau', None),
        ],
        'cfg': cfg,
        'form': form,
        'url_retour': reverse(f"antecedents_web:{prefixe}_liste"),
    }
    return render(request, 'antecedents/formulaire.html', ctx)


def _update(request, cle, pk):
    cfg = REGISTRE[cle]
    prefixe = cle.replace('-', '_')
    obj = cfg['modele'].objects.get(pk=pk)
    if request.method == 'POST':
        form = cfg['form'](request.POST, instance=obj)
        if form.is_valid():
            obj = form.save(commit=False)
            if hasattr(obj, 'cree_par') and not obj.cree_par_id:
                obj.cree_par = request.user
            obj.save()
            messages.success(request, f"{cfg['titre']} mis à jour.")
            return redirect(f"antecedents_web:{prefixe}_detail", pk=obj.pk)
    else:
        form = cfg['form'](instance=obj)
    ctx = {
        'titre_page': f"Éditer — {cfg['titre']}",
        'breadcrumb': [
            ('Accueil', reverse('antecedents_web:accueil')),
            (cfg['titre_pluriel'], reverse(f"antecedents_web:{prefixe}_liste")),
            (str(obj), reverse(f"antecedents_web:{prefixe}_detail", kwargs={'pk': obj.pk})),  # ← FIX
            ('Éditer', None),
        ],
        'cfg': cfg,
        'form': form,
        'objet': obj,
        'url_retour': reverse(f"antecedents_web:{prefixe}_detail", kwargs={'pk': obj.pk}),     # ← FIX
    }
    return render(request, 'antecedents/formulaire.html', ctx)


def _delete(request, cle, pk):
    cfg = REGISTRE[cle]
    prefixe = cle.replace('-', '_')
    obj = cfg['modele'].objects.get(pk=pk)
    if request.method == 'POST':
        obj.delete()  # soft
        messages.success(request, f"{cfg['titre']} supprimé.")
        return redirect(f"antecedents_web:{prefixe}_liste")
    ctx = {
        'titre_page': f"Supprimer — {cfg['titre']}",
        'breadcrumb': [
            ('Accueil', reverse('antecedents_web:accueil')),
            (cfg['titre_pluriel'], reverse(f"antecedents_web:{prefixe}_liste")),
            ('Supprimer', None),
        ],
        'cfg': cfg,
        'objet': obj,
        'url_retour': reverse(f"antecedents_web:{prefixe}_detail", kwargs={'pk': obj.pk}),     # ← FIX
    }
    return render(request, 'antecedents/confirm_delete.html', ctx)


# ---------------------------------------------------------------------------
# Import / Export
# ---------------------------------------------------------------------------
def _vue_import(request, cle):
    cfg = REGISTRE[cle]
    prefixe = cle.replace('-', '_')          # ← AJOUT
    nom_modele = cfg['nom_modele']
    colonnes = COLONNES_IMPORT_EXPORT[nom_modele]
    exemple = exemple_ligne_pour(nom_modele)
    rapport = None
    mode = 'valider'
    if request.method == 'POST':
        fichier = request.FILES.get('fichier')
        mode = request.POST.get('mode', 'valider')
        if fichier:
            if mode == 'executer':
                rapport = executer_import(fichier, cfg['import_form'], config_fk=FK_CONFIG[nom_modele])
                if rapport.tous_valides:
                    messages.success(request, f"{rapport.nb_valides} ligne(s) importée(s).")
            else:
                rapport = valider_import(fichier, cfg['import_form'], config_fk=FK_CONFIG[nom_modele])
    ctx = {
        'titre_page': f"Importer — {cfg['titre_pluriel']}",
        'breadcrumb': [
            ('Accueil', reverse('antecedents_web:accueil')),
            (cfg['titre_pluriel'], reverse(f"antecedents_web:{prefixe}_liste")),
            ('Importer', None),
        ],
        'cfg': cfg,
        'colonnes': [nom for _, nom in colonnes],
        'exemple': exemple,
        'rapport': rapport,
        'mode': mode,
        'url_retour': reverse(f"antecedents_web:{prefixe}_liste"),
    }
    return render(request, 'antecedents/import.html', ctx)


def _vue_export(request, cle):
    cfg = REGISTRE[cle]
    nom_modele = cfg['nom_modele']
    colonnes = COLONNES_IMPORT_EXPORT[nom_modele]
    qs = cfg['modele'].objects.all()
    ordre = ORDRE_EXPORT.get(nom_modele)
    if ordre:
        qs = qs.order_by(*ordre)

    lignes = exporter_lignes_antecedents(qs, colonnes, nom_modele)
    if request.GET.get('format') == 'xlsx':
        contenu = exporter_xlsx(lignes, [n for _, n in colonnes])
        resp = HttpResponse(
            contenu,
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        resp['Content-Disposition'] = f'attachment; filename="{nom_modele}.xlsx"'
        return resp
    contenu = exporter_csv(lignes, [n for _, n in colonnes])
    resp = HttpResponse(contenu, content_type='text/csv')
    resp['Content-Disposition'] = f'attachment; filename="{nom_modele}.csv"'
    return resp


# ---------------------------------------------------------------------------
# Fonctions de vue exposées (URLs)
# ---------------------------------------------------------------------------
def _make_urls(cle):
    return {
        'liste': lambda r: _liste(r, cle),
        'create': lambda r: _create(r, cle),
        'detail': lambda r, pk: _detail(r, cle, pk),
        'update': lambda r, pk: _update(r, cle, pk),
        'delete': lambda r, pk: _delete(r, cle, pk),
        'import': lambda r: _vue_import(r, cle),
        'export': lambda r: _vue_export(r, cle),
    }


# Exposition explicite (pour lisibilité des URLs)
medical_liste = lambda r: _liste(r, 'medical')
medical_create = lambda r: _create(r, 'medical')
medical_detail = lambda r, pk: _detail(r, 'medical', pk)
medical_update = lambda r, pk: _update(r, 'medical', pk)
medical_delete = lambda r, pk: _delete(r, 'medical', pk)
medical_import = lambda r: _vue_import(r, 'medical')
medical_export = lambda r: _vue_export(r, 'medical')

chirurgical_liste = lambda r: _liste(r, 'chirurgical')
chirurgical_create = lambda r: _create(r, 'chirurgical')
chirurgical_detail = lambda r, pk: _detail(r, 'chirurgical', pk)
chirurgical_update = lambda r, pk: _update(r, 'chirurgical', pk)
chirurgical_delete = lambda r, pk: _delete(r, 'chirurgical', pk)
chirurgical_import = lambda r: _vue_import(r, 'chirurgical')
chirurgical_export = lambda r: _vue_export(r, 'chirurgical')

familial_liste = lambda r: _liste(r, 'familial')
familial_create = lambda r: _create(r, 'familial')
familial_detail = lambda r, pk: _detail(r, 'familial', pk)
familial_update = lambda r, pk: _update(r, 'familial', pk)
familial_delete = lambda r, pk: _delete(r, 'familial', pk)
familial_import = lambda r: _vue_import(r, 'familial')
familial_export = lambda r: _vue_export(r, 'familial')

maladie_chronique_liste = lambda r: _liste(r, 'maladie-chronique')
maladie_chronique_create = lambda r: _create(r, 'maladie-chronique')
maladie_chronique_detail = lambda r, pk: _detail(r, 'maladie-chronique', pk)
maladie_chronique_update = lambda r, pk: _update(r, 'maladie-chronique', pk)
maladie_chronique_delete = lambda r, pk: _delete(r, 'maladie-chronique', pk)
maladie_chronique_import = lambda r: _vue_import(r, 'maladie-chronique')
maladie_chronique_export = lambda r: _vue_export(r, 'maladie-chronique')

allergie_liste = lambda r: _liste(r, 'allergie')
allergie_create = lambda r: _create(r, 'allergie')
allergie_detail = lambda r, pk: _detail(r, 'allergie', pk)
allergie_update = lambda r, pk: _update(r, 'allergie', pk)
allergie_delete = lambda r, pk: _delete(r, 'allergie', pk)
allergie_import = lambda r: _vue_import(r, 'allergie')
allergie_export = lambda r: _vue_export(r, 'allergie')

