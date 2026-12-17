"""
Formulaires M11 — actes (contexte patient).

Le patient est passé en paramètre `patient=` à l'instanciation.
Les visites / ATU / admissions / hospitalisations sont filtrés sur ce patient.
"""
from django import forms
from django.core.exceptions import ValidationError

from core.forms import BootstrapFormMixin, make_inline_formset
from referentiels.models import Service
from consultations.models import Visite
from parcours.models import Admission, EpisodeATU, Hospitalisation

from .models import (
    ExamenItemAdmission, ExamenItemConsultation,
    ExamenItemResultatAdmission, ExamenItemResultatConsultation,
    PrelevementExamenAdmission, PrelevementExamenConsultation,
    PrescriptionExamenAdmission, PrescriptionExamenConsultation,
    PrescriptionTraitement, Protocole, ProtocoleItem,
    SuiviTraitement, TraitementItemInstance, TraitementItemTemplate,
)


# ╔════════════════════════════════════════════════════════════╗
# ║  PRESCRIPTION EXAMEN — CONSULTATION (patient)              ║
# ╚════════════════════════════════════════════════════════════╝

class PrescriptionExamenConsultationFormPatient(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = PrescriptionExamenConsultation
        fields = [
            'visite', 'episode_atu',
            'type_examen', 'indication', 'date_heure_prescription',
            'id_prescripteur', 'service_destinataire', 'statut',
            'urgent', 'livre', 'document_associe',
        ]
        widgets = {
            'date_heure_prescription': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'indication': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, patient=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.patient = patient
        if patient:
            self.fields['visite'].queryset = Visite.objects.filter(patient=patient).order_by('-date_heure')
            self.fields['episode_atu'].queryset = EpisodeATU.objects.filter(visite__patient=patient).order_by('-date_heure_arrivee')
        else:
            self.fields['visite'].queryset = Visite.objects.none()
            self.fields['episode_atu'].queryset = EpisodeATU.objects.none()
        self.fields['episode_atu'].required = False
        self.fields['service_destinataire'].queryset = Service.objects.order_by('nom')

    def clean(self):
        cleaned = super().clean()
        visite = cleaned.get('visite')
        episode_atu = cleaned.get('episode_atu')
        if episode_atu and visite and episode_atu.visite_id != visite.pk:
            raise ValidationError("L'épisode ATU ne correspond pas à la visite.")
        return cleaned


class PrescriptionExamenAdmissionFormPatient(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = PrescriptionExamenAdmission
        fields = [
            'admission', 'hospitalisation',
            'type_examen', 'indication', 'date_heure_prescription',
            'id_prescripteur', 'service_destinataire', 'statut',
            'urgent', 'livre', 'document_associe',
        ]
        widgets = {
            'date_heure_prescription': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'indication': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, patient=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.patient = patient
        if patient:
            self.fields['admission'].queryset = Admission.objects.filter(patient=patient).order_by('-date_heure_admission')
            self.fields['hospitalisation'].queryset = Hospitalisation.objects.filter(patient=patient).order_by('-date_heure_entree')
        else:
            self.fields['admission'].queryset = Admission.objects.none()
            self.fields['hospitalisation'].queryset = Hospitalisation.objects.none()
        self.fields['hospitalisation'].required = False
        self.fields['service_destinataire'].queryset = Service.objects.order_by('nom')

    def clean(self):
        cleaned = super().clean()
        admission = cleaned.get('admission')
        hospitalisation = cleaned.get('hospitalisation')
        if hospitalisation and admission and hospitalisation.admission_id != admission.pk:
            raise ValidationError("L'hospitalisation ne correspond pas à l'admission.")
        return cleaned


# ╔════════════════════════════════════════════════════════════╗
# ║  PRESCRIPTION TRAITEMENT (patient)                         ║
# ╚════════════════════════════════════════════════════════════╝

class PrescriptionTraitementFormPatient(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = PrescriptionTraitement
        fields = [
            'visite', 'episode_atu', 'admission', 'hospitalisation',
            'version', 'type_ajustement', 'motif_ajustement',
            'date_heure', 'id_prescripteur',
            'indication', 'notes_cliniques', 'protocole_source',
        ]
        widgets = {
            'date_heure': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'motif_ajustement': forms.Textarea(attrs={'rows': 2}),
            'indication': forms.Textarea(attrs={'rows': 2}),
            'notes_cliniques': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, patient=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.patient = patient
        if patient:
            self.fields['visite'].queryset = Visite.objects.filter(patient=patient).order_by('-date_heure')
            self.fields['episode_atu'].queryset = EpisodeATU.objects.filter(visite__patient=patient).order_by('-date_heure_arrivee')
            self.fields['admission'].queryset = Admission.objects.filter(patient=patient).order_by('-date_heure_admission')
            self.fields['hospitalisation'].queryset = Hospitalisation.objects.filter(patient=patient).order_by('-date_heure_entree')
        else:
            for f in ('visite', 'episode_atu', 'admission', 'hospitalisation'):
                self.fields[f].queryset = self.fields[f].queryset.none()
        for f in ('visite', 'episode_atu', 'admission', 'hospitalisation'):
            self.fields[f].required = False
        self.fields['protocole_source'].queryset = Protocole.objects.filter(est_actif=True).order_by('categorie', 'nom')

    def clean(self):
        cleaned = super().clean()
        contextes = [cleaned.get('visite'), cleaned.get('episode_atu'),
                     cleaned.get('admission'), cleaned.get('hospitalisation')]
        if sum(1 for c in contextes if c) == 0:
            raise ValidationError("Renseigner au moins un contexte (visite, ATU, admission ou hospitalisation).")
        return cleaned


# ╔════════════════════════════════════════════════════════════╗
# ║  TRAITEMENT INSTANCE (patient)                             ║
# ╚════════════════════════════════════════════════════════════╝

class TraitementItemInstanceFormPatient(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = TraitementItemInstance
        fields = [
            'prescription', 'template_source',
            'type', 'nom', 'forme_galenique', 'dosage',
            'administration_route', 'frequence_code', 'frequence',
            'duree', 'quantite', 'date_debut', 'date_fin',
            'instructions', 'symptomatique', 'etiologique',
        ]
        widgets = {
            'date_debut': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'date_fin': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'instructions': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, patient=None, **kwargs):
        super().__init__(*args, **kwargs)
        if patient:
            self.fields['prescription'].queryset = PrescriptionTraitement.objects.filter(patient=patient).order_by('-date_heure')
        else:
            self.fields['prescription'].queryset = PrescriptionTraitement.objects.none()
        self.fields['template_source'].queryset = TraitementItemTemplate.objects.filter(est_actif=True).order_by('nom')


# ╔════════════════════════════════════════════════════════════╗
# ║  SUIVI DE TRAITEMENT (patient)                             ║
# ╚════════════════════════════════════════════════════════════╝

class SuiviTraitementFormPatient(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = SuiviTraitement
        fields = [
            'item_instance', 'type_suivi', 'date_heure_prevue',
            'date_heure_effective', 'pris', 'id_professionnel',
            'notes', 'effet_indesirable',
        ]
        widgets = {
            'date_heure_prevue': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'date_heure_effective': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'notes': forms.Textarea(attrs={'rows': 2}),
            'effet_indesirable': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, patient=None, item_instance=None, **kwargs):
        super().__init__(*args, **kwargs)
        if item_instance:
            self.fields['item_instance'].queryset = TraitementItemInstance.objects.filter(pk=item_instance.pk)
        elif patient:
            self.fields['item_instance'].queryset = TraitementItemInstance.objects.filter(prescription__patient=patient).order_by('-prescription__date_heure', 'nom')
        else:
            self.fields['item_instance'].queryset = TraitementItemInstance.objects.none()


# ╔════════════════════════════════════════════════════════════╗
# ║  RÉSULTATS (patient)                                       ║
# ╚════════════════════════════════════════════════════════════╝

class ExamenItemResultatConsultationFormPatient(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = ExamenItemResultatConsultation
        fields = [
            'valeur', 'valeurs_reference', 'interpretation',
            'conclusion', 'date_resultat', 'resultat_provisoire',
            'id_professionnel_validateur', 'date_validation',
            'document_associe',
        ]
        widgets = {
            'date_resultat': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'date_validation': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'valeur': forms.Textarea(attrs={'rows': 2}),
            'conclusion': forms.Textarea(attrs={'rows': 2}),
        }


class ExamenItemResultatAdmissionFormPatient(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = ExamenItemResultatAdmission
        fields = [
            'valeur', 'valeurs_reference', 'interpretation',
            'conclusion', 'date_resultat', 'resultat_provisoire',
            'id_professionnel_validateur', 'date_validation',
            'document_associe',
        ]
        widgets = {
            'date_resultat': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'date_validation': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'valeur': forms.Textarea(attrs={'rows': 2}),
            'conclusion': forms.Textarea(attrs={'rows': 2}),
        }


# ╔════════════════════════════════════════════════════════════╗
# ║  FORMSETS INLINE (patient)                                 ║
# ╚════════════════════════════════════════════════════════════╝

ExamenItemConsultationFormSetPatient = make_inline_formset(
    parent_model=PrescriptionExamenConsultation,
    child_model=ExamenItemConsultation,
    child_fields=['nom', 'description'],
    extra=1,
)

ExamenItemAdmissionFormSetPatient = make_inline_formset(
    parent_model=PrescriptionExamenAdmission,
    child_model=ExamenItemAdmission,
    child_fields=['nom', 'description'],
    extra=1,
)

PrelevementExamenConsultationFormSetPatient = make_inline_formset(
    parent_model=PrescriptionExamenConsultation,
    child_model=PrelevementExamenConsultation,
    child_fields=['type_prelevement', 'date_heure', 'id_professionnel', 'notes'],
    extra=0,
)

PrelevementExamenAdmissionFormSetPatient = make_inline_formset(
    parent_model=PrescriptionExamenAdmission,
    child_model=PrelevementExamenAdmission,
    child_fields=['type_prelevement', 'date_heure', 'id_professionnel', 'notes'],
    extra=0,
)

TraitementItemInstanceFormSetPatient = make_inline_formset(
    parent_model=PrescriptionTraitement,
    child_model=TraitementItemInstance,
    child_fields=[
        'type', 'nom', 'forme_galenique', 'dosage',
        'administration_route', 'frequence_code', 'frequence',
        'duree', 'quantite', 'symptomatique', 'etiologique',
    ],
    extra=1,
)


