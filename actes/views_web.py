"""Vues web M11 — actes."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.http import HttpResponse, HttpResponseRedirect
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
    AdministrationForm, AdministrationImportForm, ExamenPrescriptionForm,
    ExamenPrescriptionImportForm, ExportForm, ImportFileForm,
    PrescriptionForm, PrescriptionImportForm, PrescriptionItemForm,
    PrescriptionItemImportForm,
    FK_CONFIG, COLONNES_IMPORT_EXPORT, ORDRE_EXPORT, exemple_ligne_pour,
    PrescriptionItemInlineFormSet, AdministrationInlineFormSet,
)
from .models import Administration, ExamenPrescription, Prescription, PrescriptionItem


@login_required
def accueil(request):
    return render(request, 'actes/accueil.html', {
        'titre': 'Actes',
        'breadcrumb': [('Actes', None)],
        'stats': {
            'prescriptions': Prescription.objects.count(),
            'items': PrescriptionItem.objects.count(),
            'examens': ExamenPrescription.objects.count(),
            'examens_valides': ExamenPrescription.objects.filter(statut='valide').count(),
        },
    })


# ╔════════════════════════════════════════════════════════════╗
# ║  PRESCRIPTION — CRUD                                       ║
# ╚════════════════════════════════════════════════════════════╝

class PrescriptionListView(LoginRequiredMixin, ListView):
    model = Prescription
    template_name = 'actes/prescription_liste.html'
    paginate_by = 25
    ordering = ('-date_heure',)

    def get_queryset(self):
        qs = Prescription.objects.select_related('patient')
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
            'titre': 'Prescriptions',
            'url_create': 'actes_web:prescription_create',
            'url_update': 'actes_web:prescription_update',
            'url_delete': 'actes_web:prescription_delete',
            'url_detail': 'actes_web:prescription_detail',
            'url_import': 'actes_web:prescription_import',
            'url_export': 'actes_web:prescription_export',
            'breadcrumb': [('Actes', reverse('actes_web:accueil')), ('Prescriptions', None)],
        })
        return ctx


class PrescriptionCreateView(LoginRequiredMixin, CreateView):
    model = Prescription
    form_class = PrescriptionForm
    template_name = 'actes/prescription_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Prescription créée.')
        return reverse('actes_web:prescription_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = 'Nouvelle prescription'
        ctx['url_retour'] = reverse('actes_web:prescription_liste')
        if self.request.method == 'POST':
            ctx['inline_formset'] = PrescriptionItemInlineFormSet(
                self.request.POST, instance=getattr(self, 'object', None),
            )
        else:
            ctx['inline_formset'] = PrescriptionItemInlineFormSet(instance=None)
        ctx['inline_titre'] = 'Items de prescription'
        return ctx

    def form_valid(self, form):
        self.object = form.save()
        fs = PrescriptionItemInlineFormSet(self.request.POST, instance=self.object)
        if not fs.is_valid():
            return self.render_to_response(self.get_context_data(form=form, inline_formset=fs))
        fs.save()
        return HttpResponseRedirect(self.get_success_url())


class PrescriptionUpdateView(LoginRequiredMixin, UpdateView):
    model = Prescription
    form_class = PrescriptionForm
    template_name = 'actes/prescription_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Prescription modifiée.')
        return reverse('actes_web:prescription_detail', kwargs={'pk': self.object.pk})

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titre'] = f'Modifier — Prescription v{self.object.version}'
        ctx['url_retour'] = reverse('actes_web:prescription_detail', args=[self.object.pk])
        if self.request.method == 'POST':
            ctx['inline_formset'] = PrescriptionItemInlineFormSet(
                self.request.POST, instance=self.object,
            )
        else:
            ctx['inline_formset'] = PrescriptionItemInlineFormSet(instance=self.object)
        ctx['inline_titre'] = 'Items de prescription'
        return ctx

    def form_valid(self, form):
        self.object = form.save()
        fs = PrescriptionItemInlineFormSet(self.request.POST, instance=self.object)
        if not fs.is_valid():
            return self.render_to_response(self.get_context_data(form=form, inline_formset=fs))
        fs.save()
        return HttpResponseRedirect(self.get_success_url())


class PrescriptionDeleteView(LoginRequiredMixin, DeleteView):
    model = Prescription
    template_name = 'actes/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, 'Prescription supprimée.')
        return reverse_lazy('actes_web:prescription_liste')

    def form_valid(self, form):
        self.object.delete()
        return HttpResponseRedirect(self.get_success_url())


class PrescriptionDetailView(LoginRequiredMixin, DetailView):
    model = Prescription
    template_name = 'actes/prescription_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': f'Prescription v{self.object.version} — {self.object.patient.nom_complet}',
            'url_retour': reverse('actes_web:prescription_liste'),
            'url_update': 'actes_web:prescription_update',
            'url_delete': 'actes_web:prescription_delete',
            'items': self.object.items.order_by('nom'),
        })
        return ctx


# ╔════════════════════════════════════════════════════════════╗
# ║  PRESCRIPTION ITEM — CRUD                                  ║
# ╚════════════════════════════════════════════════════════════╝

class PrescriptionItemCreateView(LoginRequiredMixin, CreateView):
    model = PrescriptionItem
    form_class = PrescriptionItemForm
    template_name = 'actes/prescription_item_form.html'

    def get_initial(self):
        initial = super().get_initial()
        if 'prescription_pk' in self.kwargs:
            initial['prescription'] = self.kwargs['prescription_pk']
        return initial

    def get_success_url(self):
        messages.success(self.request, 'Item ajouté.')
        return reverse('actes_web:prescription_detail',
                       kwargs={'pk': self.object.prescription.pk})


class PrescriptionItemUpdateView(LoginRequiredMixin, UpdateView):
    model = PrescriptionItem
    form_class = PrescriptionItemForm
    template_name = 'actes/prescription_item_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Item modifié.')
        return reverse('actes_web:prescription_detail',
                       kwargs={'pk': self.object.prescription.pk})


# ╔════════════════════════════════════════════════════════════╗
# ║  ADMINISTRATION — CRUD                                     ║
# ╚════════════════════════════════════════════════════════════╝

class AdministrationCreateView(LoginRequiredMixin, CreateView):
    model = Administration
    form_class = AdministrationForm
    template_name = 'actes/administration_form.html'

    def get_initial(self):
        initial = super().get_initial()
        if 'item_pk' in self.kwargs:
            initial['prescription_item'] = self.kwargs['item_pk']
        return initial

    def form_valid(self, form):
        form.instance.id_professionnel = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        messages.success(self.request, 'Administration enregistrée.')
        return reverse('actes_web:prescription_detail',
                       kwargs={'pk': self.object.prescription_item.prescription.pk})


# ╔════════════════════════════════════════════════════════════╗
# ║  EXAMEN PRESCRIPTION — CRUD                                ║
# ╚════════════════════════════════════════════════════════════╝

class ExamenPrescriptionListView(LoginRequiredMixin, ListView):
    model = ExamenPrescription
    template_name = 'actes/examen_liste.html'
    paginate_by = 25
    ordering = ('-date_heure_prescription',)

    def get_queryset(self):
        qs = ExamenPrescription.objects.select_related('patient')
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(
                Q(nom_examen__icontains=q)
                | Q(patient__numero_patient__icontains=q)
                | Q(patient__nom__icontains=q)
            )
        type_ = self.request.GET.get('type')
        if type_:
            qs = qs.filter(type_examen=type_)
        statut = self.request.GET.get('statut')
        if statut:
            qs = qs.filter(statut=statut)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'form_recherche': SearchForm(self.request.GET or None),
            'q': self.request.GET.get('q', ''),
            'titre': 'Examens prescrits',
            'url_create': 'actes_web:examen_create',
            'url_update': 'actes_web:examen_update',
            'url_delete': 'actes_web:examen_delete',
            'url_detail': 'actes_web:examen_detail',
            'url_import': 'actes_web:examen_import',
            'url_export': 'actes_web:examen_export',
            'breadcrumb': [('Actes', reverse('actes_web:accueil')), ('Examens', None)],
        })
        return ctx


class ExamenPrescriptionCreateView(LoginRequiredMixin, CreateView):
    model = ExamenPrescription
    form_class = ExamenPrescriptionForm
    template_name = 'actes/examen_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Examen prescrit.')
        return reverse('actes_web:examen_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        form.instance.id_prescripteur = self.request.user
        return super().form_valid(form)


class ExamenPrescriptionUpdateView(LoginRequiredMixin, UpdateView):
    model = ExamenPrescription
    form_class = ExamenPrescriptionForm
    template_name = 'actes/examen_form.html'

    def get_success_url(self):
        messages.success(self.request, 'Examen modifié.')
        return reverse('actes_web:examen_detail', kwargs={'pk': self.object.pk})


class ExamenPrescriptionDeleteView(LoginRequiredMixin, DeleteView):
    model = ExamenPrescription
    template_name = 'actes/confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, 'Examen supprimé.')
        return reverse_lazy('actes_web:examen_liste')

    def form_valid(self, form):
        self.object.delete()
        return HttpResponseRedirect(self.get_success_url())


class ExamenPrescriptionDetailView(LoginRequiredMixin, DetailView):
    model = ExamenPrescription
    template_name = 'actes/examen_detail.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'titre': self.object.nom_examen,
            'url_retour': reverse('actes_web:examen_liste'),
            'url_update': 'actes_web:examen_update',
            'url_delete': 'actes_web:examen_delete',
            'peut_valider': self.object.statut != 'valide',
            'url_valider': 'actes_web:examen_valider',
        })
        return ctx


@login_required
def examen_valider(request, pk):
    """POST — valide un examen."""
    if request.method != 'POST':
        return redirect('actes_web:examen_detail', pk=pk)
    examen = get_object_or_404(ExamenPrescription, pk=pk)
    examen.valider(utilisateur=request.user)
    messages.success(request, 'Examen validé.')
    return redirect('actes_web:examen_detail', pk=pk)


# ╔════════════════════════════════════════════════════════════╗
# ║  IMPORT / EXPORT                                           ║
# ╚════════════════════════════════════════════════════════════╝

def _vue_import(request, *, modele, form_class, titre, url_liste_name,
                modele_label, config_fk=None):
    colonnes = COLONNES_IMPORT_EXPORT[modele_label]
    ctx = {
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
                    rapport = valider_import(fichier, form_class, config_fk=config_fk)
                else:
                    rapport = executer_import(fichier, form_class, config_fk=config_fk)
                    if rapport.tous_valides:
                        messages.success(request, f'{rapport.nb_valides} ligne(s) importée(s).')
                    else:
                        messages.warning(request, f'{rapport.nb_valides} importée(s), {rapport.nb_invalides} en erreur.')
                return render(request, 'actes/import.html', {**ctx, 'form': form, 'rapport': rapport})
            except Exception as e:
                messages.error(request, f'Erreur : {e}')
    else:
        form = ImportFileForm()
    return render(request, 'actes/import.html', {**ctx, 'form': form})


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
    return render(request, 'actes/export.html', {
        'form': form,
        'titre': f'Exporter — {modele._meta.verbose_name_plural}',
        'url_retour': url_liste_name,
        'colonnes': [nom for _, nom in colonnes],
        'breadcrumb': [(modele._meta.verbose_name_plural, url_liste_name), ('Exporter', None)],
    })


@login_required
def prescription_import(request):
    return _vue_import(request, modele=Prescription, form_class=PrescriptionImportForm,
                       titre='Prescriptions', url_liste_name='actes_web:prescription_liste',
                       modele_label='Prescription', config_fk=FK_CONFIG['Prescription'])


@login_required
def prescription_export(request):
    return _vue_export(request, modele=Prescription, modele_label='Prescription',
                       prefixe='prescriptions', url_liste_name='actes_web:prescription_liste')


@login_required
def examen_import(request):
    return _vue_import(request, modele=ExamenPrescription, form_class=ExamenPrescriptionImportForm,
                       titre='Examens', url_liste_name='actes_web:examen_liste',
                       modele_label='ExamenPrescription', config_fk=FK_CONFIG['ExamenPrescription'])


@login_required
def examen_export(request):
    return _vue_export(request, modele=ExamenPrescription, modele_label='ExamenPrescription',
                       prefixe='examens', url_liste_name='actes_web:examen_liste')


