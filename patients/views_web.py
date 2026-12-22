from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Q
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse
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
from geographie.models import Commune, Fokontany
from .models import Patient, PersonneContacter, DocumentPatient
from .forms import (
    PatientForm, PersonneContacterForm, DocumentPatientForm,
    PatientImportForm, PersonneContacterImportForm, DocumentPatientImportForm,
    PersonneContacterInlineFormSet,
    ImportFileForm, ExportForm,
    FK_CONFIG, COLONNES_IMPORT_EXPORT, ORDRE_EXPORT, exemple_ligne_pour,
)
from nutrition.models import Alimentation, Allaitement, VaccinationPev, VaccinationHorsPev
from obstetrique.models import Grossesse, Accouchement
from social.models import Social
from developpement.models import DeveloppementPsychomoteur, DeveloppementStaturoPonderal, TannerFille, TannerGarcon

# from observations.services import get_observations_context
# ===========================================================================
# Accueil
# ===========================================================================
@login_required
def accueil(request):
    return render(request, 'patients/accueil.html', {
        'total_patients': Patient.objects.count(),
        'total_contacts': PersonneContacter.objects.count(),
        'total_documents': DocumentPatient.objects.count(),
        'total_fokontany_libres': Patient.objects.filter(
            fokontany__isnull=True
        ).exclude(fokontany_libre='').values('fokontany_libre').distinct().count(),
    })


# ===========================================================================
# API anti-doublon + cascading
# ===========================================================================
@login_required
def api_recherche_doublon(request):
    """
    GET /patients/api/recherche-doublon/?nom=&prenom=&date_naissance=&genre=&telephone=
    Retourne les patients correspondants (max 10).
    """
    qs = Patient.objects.rechercher(
        nom=request.GET.get('nom'),
        prenom=request.GET.get('prenom'),
        date_naissance=request.GET.get('date_naissance') or None,
        genre=request.GET.get('genre'),
        telephone=request.GET.get('telephone'),
    )[:10]
    return JsonResponse({
        'count': qs.count() if hasattr(qs, 'count') else len(qs),
        'results': [
            {
                'id': str(p.pk),
                'numero': p.numero_patient,
                'nom_complet': p.nom_complet,
                'date_naissance': p.date_naissance.isoformat(),
                'genre': p.get_genre_display(),
                'telephone': p.telephone,
            }
            for p in qs
        ],
    })


@login_required
def api_fokontany(request):
    """GET /patients/api/fokontany/?commune=<uuid>"""
    commune_id = request.GET.get('commune')
    qs = Fokontany.objects.all().order_by('nom')
    if commune_id:
        qs = qs.filter(commune_id=commune_id)
    return JsonResponse({
        'results': [{'id': str(f.pk), 'code': f.code, 'nom': f.nom} for f in qs],
    })


# ===========================================================================
# Liste patients
# ===========================================================================
class PatientListView(LoginRequiredMixin, ListView):
    model = Patient
    template_name = 'patients/liste.html'
    paginate_by = 25
    ordering = ('nom', 'prenom')

    def get_queryset(self):
        qs = Patient.objects.select_related('commune', 'fokontany')
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(
                Q(numero_patient__icontains=q)
                | Q(nom__icontains=q)
                | Q(prenom__icontains=q)
                | Q(telephone__icontains=q)
            )
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'form_recherche': SearchForm(self.request.GET or None),
            'q': self.request.GET.get('q', ''),
            'titre': 'Patients',
            'url_create': 'patients_web:patient_create',
            'url_update': 'patients_web:patient_update',
            'url_delete': 'patients_web:patient_delete',
            'url_detail': 'patients_web:patient_detail',
            'url_import': 'patients_web:patient_import',
            'url_export': 'patients_web:patient_export',
            'breadcrumb': [('Patients', None)],
        })
        return ctx


# ===========================================================================
# Création patient
# ===========================================================================
class PatientCreateView(LoginRequiredMixin, CreateView):
    model = Patient
    form_class = PatientForm
    template_name = 'patients/form.html'

    def get_success_url(self):
        messages.success(self.request, f'Patient « {self.object.nom_complet} » créé.')
        return reverse_lazy('patients_web:patient_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = 'Nouveau patient'
        ctx['url_retour'] = reverse('patients_web:patient_liste')
        ctx['breadcrumb'] = [('Patients', reverse('patients_web:patient_liste')), ('Nouveau', None)]
        if self.request.method == 'POST':
            ctx['inline_formset'] = PersonneContacterInlineFormSet(
                self.request.POST, instance=getattr(self, 'object', None),
            )
        else:
            ctx['inline_formset'] = PersonneContacterInlineFormSet(instance=None)
        ctx['inline_titre'] = 'Personnes à contacter'
        return ctx

    def form_valid(self, form):
        self.object = form.save()
        fs = PersonneContacterInlineFormSet(self.request.POST, instance=self.object)
        if not fs.is_valid():
            return self.render_to_response(self.get_context_data(form=form, inline_formset=fs))
        fs.save()
        return HttpResponseRedirect(self.get_success_url())


# ===========================================================================
# Mise à jour patient
# ===========================================================================
class PatientUpdateView(LoginRequiredMixin, UpdateView):
    model = Patient
    form_class = PatientForm
    template_name = 'patients/form.html'

    def get_success_url(self):
        messages.success(self.request, f'Patient « {self.object.nom_complet} » modifié.')
        return reverse_lazy('patients_web:patient_detail', kwargs={'pk': self.object.pk})
    
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        url_detail = reverse('patients_web:patient_detail', args=[self.object.pk])
        ctx['titre'] = f'Modifier — {self.object.nom_complet}'
        ctx['url_retour'] = url_detail       # ← URL résolue, pas un nom
        ctx['breadcrumb'] = [
            ('Patients', reverse('patients_web:patient_liste')),
            (self.object.nom_complet, url_detail),
            ('Modifier', None),
        ]
        if self.request.method == 'POST':
            ctx['inline_formset'] = PersonneContacterInlineFormSet(
                self.request.POST, instance=self.object,
            )
        else:
            ctx['inline_formset'] = PersonneContacterInlineFormSet(instance=self.object)
        ctx['inline_titre'] = 'Personnes à contacter'
        return ctx

    def form_valid(self, form):
        self.object = form.save()
        fs = PersonneContacterInlineFormSet(self.request.POST, instance=self.object)
        if not fs.is_valid():
            return self.render_to_response(self.get_context_data(form=form, inline_formset=fs))
        fs.save()
        return HttpResponseRedirect(self.get_success_url())
    

# ===========================================================================
# Suppression patient
# ===========================================================================
class PatientDeleteView(LoginRequiredMixin, DeleteView):
    model = Patient
    template_name = 'patients/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, f'Patient « {self.object.nom_complet} » supprimé.')
        return reverse_lazy('patients_web:patient_liste')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = f'Supprimer — {self.object.nom_complet}'
        ctx['url_retour'] = reverse('patients_web:patient_liste')
        return ctx


# ===========================================================================
# Détail patient (avec onglets)
# ===========================================================================
class PatientDetailView(LoginRequiredMixin, DetailView):
    model = Patient
    template_name = 'patients/detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': self.object.nom_complet,
            'url_retour': reverse('patients_web:patient_liste'),
            'url_update': 'patients_web:patient_update',
            'url_delete': 'patients_web:patient_delete',
            'contacts': self.object.contacts.order_by('-principal', 'nom'),
            'documents': self.object.documents.order_by('-created_at'),
            'onglet_actif': self.request.GET.get('onglet', 'infos'),
            
            # MODULE M06 — NUTRITION
            
            'allaitement': (
                Allaitement.objects.select_related('cree_par').filter(patient=self.object).first()
            ),
            'alimentations': (
                Alimentation.objects.select_related('cree_par').filter(patient=self.object).order_by('-created_at')
            ),
            'vaccination_pev': (
                VaccinationPev.objects.select_related('cree_par').filter(patient=self.object).first()
            ),
            'vaccinations_hors_pev': (
                VaccinationHorsPev.objects.select_related('cree_par').filter(patient=self.object).order_by('-date')
            ),
            
            'grossesse': (Grossesse.objects.select_related('cree_par').filter(patient=self.object)),
            'accouchements': (Accouchement.objects.select_related('cree_par').filter(patient=self.object)),
            'fiche_sociale': (Social.objects.select_related('cree_par').filter(patient=self.object).first()),
            'pychomoteur': (DeveloppementPsychomoteur.objects.select_related('cree_par').filter(patient=self.object)),
            'staturo_ponderal': (DeveloppementStaturoPonderal.objects.select_related('cree_par').filter(patient=self.object)),
            'tanner_garcon': (TannerGarcon.objects.select_related('cree_par').filter(patient=self.object)),
            'tanner_fille': (TannerFille.objects.select_related('cree_par').filter(patient=self.object)),

        })
        # ctx.update(get_observations_context(self.object))
        
        return ctx


# ===========================================================================
# Documents — CRUD dédié (hors inline)
# ===========================================================================
class DocumentPatientCreateView(LoginRequiredMixin, CreateView):
    model = DocumentPatient
    form_class = DocumentPatientForm
    template_name = 'patients/document_form.html'

    def get_patient(self):
        return get_object_or_404(Patient, pk=self.kwargs['patient_pk'])

    def get_success_url(self):
        messages.success(self.request, 'Document ajouté.')
        return reverse('patients_web:patient_detail', kwargs={'pk': self.kwargs['patient_pk']}) + '?onglet=documents'

    def form_valid(self, form):
        form.instance.patient = self.get_patient()
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        patient = self.get_patient()
        ctx['titre'] = 'Ajouter un document'
        ctx['patient'] = patient
        ctx['url_retour'] = reverse('patients_web:patient_detail', args=[patient.pk])
        return ctx


class DocumentPatientUpdateView(LoginRequiredMixin, UpdateView):
    model = DocumentPatient
    form_class = DocumentPatientForm
    template_name = 'patients/document_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Document modifié.')
        return reverse('patients_web:patient_detail', kwargs={'pk': self.object.patient.pk}) + '?onglet=documents'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = f'Modifier — {self.object.titre}'
        ctx['patient'] = self.object.patient
        ctx['url_retour'] = reverse('patients_web:patient_detail', args=[self.object.patient.pk])
        return ctx
    

class DocumentPatientDeleteView(LoginRequiredMixin, DeleteView):
    model = DocumentPatient
    template_name = 'patients/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, 'Document supprimé (fichier conservé).')
        return reverse('patients_web:patient_detail', kwargs={'pk': self.object.patient.pk}) + '?onglet=documents'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = f'Supprimer — {self.object.titre}'
        ctx['url_retour'] = reverse('patients_web:patient_detail', args=[self.object.patient.pk])
        ctx['warning_extra'] = 'Le fichier restera archivé sur le disque (traçabilité médicale).'
        return ctx


# ===========================================================================
# Vue « Promouvoir les fokontany libres »
# ===========================================================================
@login_required
def fokontany_libres(request):
    """
    Liste les valeurs distinctes de fokontany_libre (non vides),
    avec le nombre de patients associés, et permet de créer le fokontany
    dans le référentiel + rattacher les patients.
    """
    valeurs = (
        Patient.objects
        .filter(fokontany__isnull=True)
        .exclude(fokontany_libre='')
        .values('fokontany_libre', 'commune__nom', 'commune_id')
        .annotate(nb=Count('id'))
        .order_by('-nb', 'fokontany_libre')
    )
    return render(request, 'patients/fokontany_libres.html', {
        'valeurs': valeurs,
        'communes': Commune.objects.order_by('nom'),
        'titre': 'Fokontany en saisie libre',
        'breadcrumb': [('Patients', reverse('patients_web:patient_liste')), ('Fokontany libres', None)],
    })


@login_required
def fokontany_libre_promouvoir(request):
    """
    POST /patients/fokontany-libres/promouvoir/
    Champ : fokontany_libre, commune_id, code, nom (optionnel)
    Crée le Fokontany dans le référentiel et rattache tous les patients
    qui avaient ce fokontany_libre (dans la même commune).
    """
    if request.method != 'POST':
        return redirect('patients_web:fokontany_libres')

    libelle = request.POST.get('fokontany_libre', '').strip()
    commune_id = request.POST.get('commune_id')
    code = request.POST.get('code', '').strip()
    nom = request.POST.get('nom', libelle).strip()

    if not (libelle and commune_id and code):
        messages.error(request, 'Champs manquants (commune, code).')
        return redirect('patients_web:fokontany_libres')

    commune = get_object_or_404(Commune, pk=commune_id)
    if Fokontany.objects.filter(code=code).exists():
        messages.error(request, f'Le code « {code} » existe déjà.')
        return redirect('patients_web:fokontany_libres')

    fok = Fokontany.objects.create(commune=commune, code=code, nom=nom)
    nb = (
        Patient.objects
        .filter(fokontany__isnull=True, fokontany_libre=libelle, commune=commune)
        .update(fokontany=fok, fokontany_libre='')
    )
    messages.success(request, f'Fokontany « {fok.nom} » créé. {nb} patient(s) rattaché(s).')
    return redirect('patients_web:fokontany_libres')


# ===========================================================================
# Import / Export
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
                return render(request, 'patients/import.html', {
                    'form': form, 'rapport': rapport, 'titre': titre,
                    'url_retour': url_liste_name, 'colonnes_exemple': colonnes_exemple,
                    'exemple_ligne': exemple_ligne,
                    'breadcrumb': [(titre, url_liste_name), ('Importer', None)],
                })
            except Exception as e:
                messages.error(request, f'Erreur lors de la lecture du fichier : {e}')
    else:
        form = ImportFileForm()

    return render(request, 'patients/import.html', {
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
            ordre = ORDRE_EXPORT.get(modele_label)
            if ordre:
                qs = qs.order_by(*ordre)
            else:
                qs = qs.order_by('nom', 'prenom') if hasattr(modele, 'nom') else qs.order_by('created_at')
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
    return render(request, 'patients/export.html', {
        'form': form, 'titre': f'Exporter — {modele._meta.verbose_name_plural}',
        'url_retour': url_liste_name,
        'colonnes': [nom for _, nom in colonnes],
        'breadcrumb': [(modele._meta.verbose_name_plural, url_liste_name), ('Exporter', None)],
    })


# Wrappers Patient
@login_required
def patient_import(request):
    return _vue_import(
        request, modele=Patient, form_class=PatientImportForm, titre='Patients',
        url_liste_name='patients_web:patient_liste', modele_label='Patient',
        config_fk=FK_CONFIG['Patient'],
        fallbacks={
            'fokontany_code': ('fokontany_libre', Fokontany, 'code'),
        },
    )


@login_required
def patient_export(request):
    return _vue_export(request, modele=Patient, modele_label='Patient',
                       prefixe='patients', url_liste_name='patients_web:patient_liste')


# Wrappers PersonneContacter
@login_required
def contact_import(request):
    return _vue_import(
        request, modele=PersonneContacter, form_class=PersonneContacterImportForm,
        titre='Contacts', url_liste_name='patients_web:contact_liste',
        modele_label='PersonneContacter', config_fk=FK_CONFIG['PersonneContacter'],
    )


@login_required
def contact_export(request):
    return _vue_export(request, modele=PersonneContacter, modele_label='PersonneContacter',
                       prefixe='contacts', url_liste_name='patients_web:contact_liste')


# Wrappers DocumentPatient
@login_required
def document_import(request):
    return _vue_import(
        request, modele=DocumentPatient, form_class=DocumentPatientImportForm,
        titre='Documents', url_liste_name='patients_web:document_liste',
        modele_label='DocumentPatient', config_fk=FK_CONFIG['DocumentPatient'],
    )


@login_required
def document_export(request):
    return _vue_export(request, modele=DocumentPatient, modele_label='DocumentPatient',
                       prefixe='documents', url_liste_name='patients_web:document_liste')


# ===========================================================================
# Vues liste pour contacts et documents (pour l'import/export)
# ===========================================================================
class ContactListView(LoginRequiredMixin, ListView):
    model = PersonneContacter
    template_name = 'patients/liste_simple.html'
    paginate_by = 50
    ordering = ('patient__numero_patient', 'nom')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': 'Contacts',
            'url_import': 'patients_web:contact_import',
            'url_export': 'patients_web:contact_export',
            'breadcrumb': [('Contacts', None)],
        })
        return ctx


class DocumentListView(LoginRequiredMixin, ListView):
    model = DocumentPatient
    template_name = 'patients/liste_simple.html'
    paginate_by = 50
    ordering = ('-created_at',)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': 'Documents',
            'url_import': 'patients_web:document_import',
            'url_export': 'patients_web:document_export',
            'breadcrumb': [('Documents', None)],
        })
        return ctx

