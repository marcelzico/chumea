from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView,
)

from core.forms import SearchForm
from core.imports import (
    valider_import, executer_import,
    exporter_csv, exporter_xlsx, exporter_lignes,
)
from .models import Profil, Utilisateur
from .forms import (
    ProfilForm, UtilisateurCreateForm, UtilisateurUpdateForm,
    SetPasswordForm, UtilisateurImportForm,
    ImportFileForm, ExportForm,
    FK_CONFIG, COLONNES_IMPORT_EXPORT, ORDRE_EXPORT, exemple_ligne_pour,
)


# ===========================================================================
# Accueil
# ===========================================================================
@login_required
def accueil(request):
    return render(request, 'utilisateur/accueil.html', {
        'total_profils': Profil.objects.count(),
        'total_utilisateurs': Utilisateur.objects.count(),
        'total_medecins': Utilisateur.objects.filter(profil_code='medecin').count(),
        'total_infirmiers': Utilisateur.objects.filter(profil_code='infirmier').count(),
        'total_administrateurs': Utilisateur.objects.filter(profil_code='administrateur').count(),
        'total_stagiaires': Utilisateur.objects.filter(profil_code='stagiaire').count(),
        'total_etudiants': Utilisateur.objects.filter(profil_code='etudiant').count(),
        'total_responsables': Utilisateur.objects.filter(profil_code='responsable_service').count(),
    })


# ===========================================================================
# Mixins
# ===========================================================================
class UserListView(LoginRequiredMixin, ListView):
    template_name = 'utilisateur/liste.html'
    paginate_by = 25
    ordering = None
    search_fields = ('nom', 'prenom', 'email')
    titre = ''
    url_create = ''
    url_update = ''
    url_delete = ''
    url_detail = ''
    url_import = ''
    url_export = ''
    url_export_liste = ''  # URL de la liste pour le breadcrumb (parfois la même)
    colonnes = []
    profil_code_filtre = None  # si défini, filtre le queryset

    def get_queryset(self):
        qs = super().get_queryset()
        if self.profil_code_filtre:
            qs = qs.filter(profil_code=self.profil_code_filtre)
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
        """Choisit un tri valide selon les champs du modèle :
        'nom'+'prenom' si dispo, sinon 'libelle', sinon 'code'."""
        if self.ordering:
            return self.ordering
        champs = {f.name for f in self.model._meta.fields}
        if 'nom' in champs:
            return ('nom', 'prenom') if 'prenom' in champs else ('nom',)
        if 'libelle' in champs:
            return ('libelle',)
        if 'code' in champs:
            return ('code',)
        return ()


# ===========================================================================
# Profil
# ===========================================================================
class ProfilListView(UserListView):
    model = Profil
    titre = 'Profils'
    url_create = 'utilisateur_web:profil_create'
    url_update = 'utilisateur_web:profil_update'
    url_delete = 'utilisateur_web:profil_delete'
    url_detail = 'utilisateur_web:profil_detail'
    url_import = 'utilisateur_web:profil_import'
    url_export = 'utilisateur_web:profil_export'
    search_fields = ('code', 'libelle')
    ordering = ('libelle',)
    colonnes = [
        ('code', 'Code'),
        ('libelle', 'Libellé'),
    ]


class ProfilCreateView(LoginRequiredMixin, CreateView):
    model = Profil
    form_class = ProfilForm
    template_name = 'utilisateur/form.html'

    def get_success_url(self):
        messages.success(self.request, f'Profil « {self.object.libelle} » créé.')
        return reverse_lazy('utilisateur_web:profil_liste')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = 'Nouveau — Profil'
        ctx['url_retour'] = reverse('utilisateur_web:profil_liste')
        ctx['breadcrumb'] = [('Profils', reverse('utilisateur_web:profil_liste')), ('Nouveau', None)]
        return ctx


class ProfilUpdateView(LoginRequiredMixin, UpdateView):
    model = Profil
    form_class = ProfilForm
    template_name = 'utilisateur/form.html'

    def get_success_url(self):
        messages.success(self.request, f'Profil « {self.object.libelle} » modifié.')
        return reverse_lazy('utilisateur_web:profil_liste')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = f'Modifier — {self.object.libelle}'
        ctx['url_retour'] = reverse('utilisateur_web:profil_liste')
        ctx['breadcrumb'] = [('Profils', reverse('utilisateur_web:profil_liste')), (self.object.libelle, None)]
        return ctx


class ProfilDeleteView(LoginRequiredMixin, DeleteView):
    model = Profil
    template_name = 'utilisateur/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, f'Profil « {self.object.libelle} » supprimé.')
        return reverse_lazy('utilisateur_web:profil_liste')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = f'Supprimer — {self.object.libelle}'
        ctx['url_retour'] = reverse('utilisateur_web:profil_liste')
        return ctx


class ProfilDetailView(LoginRequiredMixin, DetailView):
    model = Profil
    template_name = 'utilisateur/detail_profil.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = f'Profil — {self.object.libelle}'
        ctx['url_retour'] = reverse('utilisateur_web:profil_liste')
        ctx['url_update'] = 'utilisateur_web:profil_update'
        ctx['url_delete'] = 'utilisateur_web:profil_delete'
        ctx['utilisateurs'] = self.object.utilisateurs.all()[:50]
        return ctx


# ===========================================================================
# Utilisateur — vue globale
# ===========================================================================
class UtilisateurListView(UserListView):
    model = Utilisateur
    titre = 'Utilisateurs'
    url_create = 'utilisateur_web:utilisateur_create'
    url_update = 'utilisateur_web:utilisateur_update'
    url_delete = 'utilisateur_web:utilisateur_delete'
    url_detail = 'utilisateur_web:utilisateur_detail'
    url_import = 'utilisateur_web:utilisateur_import'
    url_export = 'utilisateur_web:utilisateur_export'
    search_fields = ('nom', 'prenom', 'email', 'telephone')
    colonnes = [
        ('nom', 'Nom'),
        ('prenom', 'Prénom'),
        ('email', 'Email'),
        ('profil_code', 'Profil'),
        ('is_active', 'Actif'),
    ]


class UtilisateurCreateView(LoginRequiredMixin, CreateView):
    model = Utilisateur
    form_class = UtilisateurCreateForm
    template_name = 'utilisateur/form.html'

    def get_success_url(self):
        messages.success(self.request, f'Utilisateur « {self.object.nom_complet} » créé.')
        return reverse_lazy('utilisateur_web:utilisateur_liste')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = 'Nouvel utilisateur'
        ctx['url_retour'] = reverse('utilisateur_web:utilisateur_liste')
        ctx['breadcrumb'] = [('Utilisateurs', reverse('utilisateur_web:utilisateur_liste')), ('Nouveau', None)]
        return ctx


class UtilisateurUpdateView(LoginRequiredMixin, UpdateView):
    model = Utilisateur
    form_class = UtilisateurUpdateForm
    template_name = 'utilisateur/form.html'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['current_user'] = self.request.user
        return kwargs

    def get_success_url(self):
        messages.success(self.request, f'Utilisateur « {self.object.nom_complet} » modifié.')
        return reverse_lazy('utilisateur_web:utilisateur_liste')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        url_detail = reverse('utilisateur_web:utilisateur_detail', args=[self.object.pk])
        ctx['titre'] = f'Modifier — {self.object.nom_complet}'
        ctx['url_retour'] = url_detail                    # ← URL résolue vers DÉTAIL
        ctx['breadcrumb'] = [
            ('Utilisateurs', reverse('utilisateur_web:utilisateur_liste')),
            (self.object.nom_complet, url_detail),
            ('Modifier', None),
        ]
        ctx['url_set_password'] = reverse('utilisateur_web:utilisateur_set_password', args=[self.object.pk])
        return ctx
    

class UtilisateurDeleteView(LoginRequiredMixin, DeleteView):
    model = Utilisateur
    template_name = 'utilisateur/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, f'Utilisateur « {self.object.nom_complet} » supprimé.')
        return reverse_lazy('utilisateur_web:utilisateur_liste')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = f'Supprimer — {self.object.nom_complet}'
        ctx['url_retour'] = reverse('utilisateur_web:utilisateur_liste')
        return ctx


class UtilisateurDetailView(LoginRequiredMixin, DetailView):
    model = Utilisateur
    template_name = 'utilisateur/detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = f'Utilisateur — {self.object.nom_complet}'
        ctx['url_retour'] = reverse('utilisateur_web:utilisateur_liste')
        ctx['url_update'] = 'utilisateur_web:utilisateur_update'
        ctx['url_delete'] = 'utilisateur_web:utilisateur_delete'
        ctx['url_set_password'] = 'utilisateur_web:utilisateur_set_password'
        return ctx


@login_required
def utilisateur_set_password(request, pk):
    user = get_object_or_404(Utilisateur, pk=pk)
    if request.method == 'POST':
        form = SetPasswordForm(request.POST, user=user)
        if form.is_valid():
            user.set_password(form.cleaned_data['password1'])
            user.save()
            messages.success(request, f'Mot de passe de « {user.nom_complet} » réinitialisé.')
            return redirect('utilisateur_web:utilisateur_detail', pk=user.pk)
    else:
        form = SetPasswordForm(user=user)
    return render(request, 'utilisateur/set_password.html', {
        'form': form,
        'utilisateur': user,
        'titre': f'Réinitialiser le mot de passe — {user.nom_complet}',
        'url_retour': 'utilisateur_web:utilisateur_detail',
        'breadcrumb': [
            ('Utilisateurs', reverse('utilisateur_web:utilisateur_liste')),
            (user.nom_complet, reverse('utilisateur_web:utilisateur_detail', args=[user.pk])),
            ('Mot de passe', None),
        ],
    })


# ===========================================================================
# Listes par rôle (proxies)
# ===========================================================================
class MedecinListView(UtilisateurListView):
    titre = 'Médecins'
    profil_code_filtre = 'medecin'


class InfirmierListView(UtilisateurListView):
    titre = 'Infirmiers(ères)'
    profil_code_filtre = 'infirmier'


class AdministrateurListView(UtilisateurListView):
    titre = 'Administrateurs'
    profil_code_filtre = 'administrateur'


class StagiaireListView(UtilisateurListView):
    titre = 'Stagiaires'
    profil_code_filtre = 'stagiaire'


class EtudiantListView(UtilisateurListView):
    titre = 'Étudiants'
    profil_code_filtre = 'etudiant'


class ResponsableListView(UtilisateurListView):
    titre = 'Responsables de service'
    profil_code_filtre = 'responsable_service'


# ===========================================================================
# Import / Export génériques
# ===========================================================================
def _vue_import(request, *, modele, form_class, titre, url_liste_name,
                modele_label, config_fk=None, colonnes_key=None):
    colonnes_key = colonnes_key or f'{modele_label}Import'
    if colonnes_key not in COLONNES_IMPORT_EXPORT:
        colonnes_key = modele_label
    colonnes = COLONNES_IMPORT_EXPORT[colonnes_key]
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
                return render(request, 'utilisateur/import.html', {
                    'form': form, 'rapport': rapport, 'titre': titre,
                    'url_retour': url_liste_name, 'colonnes_exemple': colonnes_exemple,
                    'exemple_ligne': exemple_ligne,
                    'breadcrumb': [(titre, url_liste_name), ('Importer', None)],
                })
            except Exception as e:
                messages.error(request, f'Erreur lors de la lecture du fichier : {e}')
    else:
        form = ImportFileForm()

    return render(request, 'utilisateur/import.html', {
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

    return render(request, 'utilisateur/export.html', {
        'form': form,
        'titre': f'Exporter — {modele._meta.verbose_name_plural}',
        'url_retour': url_liste_name,
        'colonnes': [nom for _, nom in colonnes],
        'breadcrumb': [(modele._meta.verbose_name_plural, url_liste_name), ('Exporter', None)],
    })


# Wrappers Profil
@login_required
def profil_import(request):
    return _vue_import(request, modele=Profil, form_class=ProfilForm, titre='Profils',
                       url_liste_name='utilisateur_web:profil_liste', modele_label='Profil')

@login_required
def profil_export(request):
    return _vue_export(request, modele=Profil, modele_label='Profil',
                       prefixe='profils', url_liste_name='utilisateur_web:profil_liste')


# Wrappers Utilisateur (import spécial avec mot de passe)
@login_required
def utilisateur_import(request):
    return _vue_import(request, modele=Utilisateur, form_class=UtilisateurImportForm,
                       titre='Utilisateurs', url_liste_name='utilisateur_web:utilisateur_liste',
                       modele_label='Utilisateur', config_fk=FK_CONFIG['Utilisateur'],
                       colonnes_key='UtilisateurImport')

@login_required
def utilisateur_export(request):
    return _vue_export(request, modele=Utilisateur, modele_label='Utilisateur',
                       prefixe='utilisateurs', url_liste_name='utilisateur_web:utilisateur_liste')