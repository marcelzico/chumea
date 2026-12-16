from django import forms
from django.core.exceptions import ValidationError

from core.forms import BootstrapFormMixin, make_inline_formset
from .models import Patient, PersonneContacter, DocumentPatient
from .constants import (
    GENRE_CHOICES, CONTACT_CHOIX, QUALITE_CHOICES,
    GROUPE_SANGUIN_CHOICES, CONTEXTE_DOCUMENT_CHOICES, STATUT_DOCUMENT_CHOICES,
)
from geographie.models import Commune, Fokontany


# ===========================================================================
# Patient
# ===========================================================================
class PatientForm(BootstrapFormMixin, forms.ModelForm):
    numero_patient = forms.CharField(
        label='Numéro patient',
        required=False,
        help_text='Laisser vide pour génération automatique.',
        widget=forms.TextInput(attrs={'placeholder': 'PAT-2026-000001'}),
    )
    forcer_incoherence = forms.BooleanField(
        label="Forcer l'incohérence commune/fokontany",
        required=False,
        help_text="Cocher uniquement si vous êtes sûr de la saisie.",
    )

    class Meta:
        model = Patient
        fields = [
            'numero_patient', 'nom', 'prenom', 'genre', 'date_naissance',
            'lieu_naissance', 'adresse_exacte', 'commune', 'fokontany',
            'fokontany_libre', 'telephone', 'groupe_sanguin',
        ]
        widgets = {
            'date_naissance': forms.DateInput(attrs={'type': 'date'}),
            'adresse_exacte': forms.Textarea(attrs={'rows': 2}),
            'fokontany_libre': forms.TextInput(attrs={'placeholder': 'ex. Ambohimiandra Centre'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['commune'].queryset = Commune.objects.order_by('nom')
        self.fields['fokontany'].queryset = Fokontany.objects.select_related('commune').order_by('nom')
        # Si on édite un patient existant, pré-remplir le numéro
        if self.instance and self.instance.pk:
            self.fields['numero_patient'].initial = self.instance.numero_patient

    def clean_numero_patient(self):
        val = (self.cleaned_data.get('numero_patient') or '').strip()
        if not val:
            # Sera généré par save()
            return ''
        qs = Patient.all_objects.filter(numero_patient=val)
        if self.instance and self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise ValidationError("Ce numéro patient est déjà utilisé.")
        return val

    def clean(self):
        cleaned = super().clean()
        # Propager le flag à l'instance pour le clean() du modèle
        self.instance._forcer_incoherence = cleaned.get('forcer_incoherence', False)
        return cleaned


# ===========================================================================
# Personne à contacter
# ===========================================================================
class PersonneContacterForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = PersonneContacter
        fields = ['nom', 'prenom', 'relation', 'qualite', 'telephone', 'adresse', 'principal']
        widgets = {'adresse': forms.Textarea(attrs={'rows': 2})}


# ===========================================================================
# Document
# ===========================================================================
class DocumentPatientForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = DocumentPatient
        fields = ['titre', 'fichier', 'contexte', 'statut', 'description']
        widgets = {'description': forms.Textarea(attrs={'rows': 3})}


# ===========================================================================
# Inline contacts (dans le formulaire Patient)
# ===========================================================================
PersonneContacterInlineFormSet = make_inline_formset(
    parent_model=Patient,
    child_model=PersonneContacter,
    child_fields=['nom', 'prenom', 'relation', 'qualite', 'telephone', 'principal'],
    extra=1,
)


# ===========================================================================
# Import / Export — source de vérité
# ===========================================================================
FK_CONFIG = {
    'Patient': {
        'commune_code': ('commune', Commune, 'code'),
        # fokontany_code est OPTIONNEL : si absent ou introuvable → fokontany_libre
        'fokontany_code': ('fokontany', Fokontany, 'code'),
    },
    'PersonneContacter': {
        'patient_numero': ('patient', Patient, 'numero_patient'),
    },
    'DocumentPatient': {
        'patient_numero': ('patient', Patient, 'numero_patient'),
    },
}

COLONNES_IMPORT_EXPORT = {
    'Patient': [
        ('numero_patient', 'numero_patient'),
        ('nom', 'nom'),
        ('prenom', 'prenom'),
        ('genre', 'genre'),
        ('date_naissance', 'date_naissance'),
        ('lieu_naissance', 'lieu_naissance'),
        ('adresse_exacte', 'adresse_exacte'),
        ('commune__code', 'commune_code'),
        ('fokontany__code', 'fokontany_code'),
        ('fokontany_libre', 'fokontany_libre'),
        ('telephone', 'telephone'),
        ('groupe_sanguin', 'groupe_sanguin'),
    ],
    'PersonneContacter': [
        ('patient__numero_patient', 'patient_numero'),
        ('nom', 'nom'),
        ('prenom', 'prenom'),
        ('relation', 'relation'),
        ('qualite', 'qualite'),
        ('telephone', 'telephone'),
        ('adresse', 'adresse'),
        ('principal', 'principal'),
    ],
    'DocumentPatient': [
        ('patient__numero_patient', 'patient_numero'),
        ('titre', 'titre'),
        ('contexte', 'contexte'),
        ('statut', 'statut'),
        ('description', 'description'),
    ],
}

ORDRE_EXPORT = {
    'Patient': None,
    'PersonneContacter': ('patient__numero_patient', 'nom'),
    'DocumentPatient': ('patient__numero_patient', 'titre'),
}


_EXEMPLES_VALEURS = {
    'numero_patient': 'PAT-2026-000001',
    'nom': 'Rakoto',
    'prenom': 'Jean',
    'genre': 'M',
    'date_naissance': '2020-03-15',
    'lieu_naissance': 'Antananarivo',
    'adresse_exacte': 'Lot II A 12 Ambohomiandra',
    'commune_code': 'AMB-COM',
    'fokontany_code': 'AMB-FKT',
    'fokontany_libre': '',
    'telephone': '+261 34 000 0000',
    'groupe_sanguin': 'O+',
    'patient_numero': 'PAT-2026-000001',
    'relation': 'pere',
    'qualite': 'parent',
    'adresse': 'Même adresse',
    'principal': 'true',
    'titre': 'Acte de naissance',
    'contexte': 'admission',
    'statut': 'valide',
    'description': '',
}


def exemple_ligne_pour(modele_label: str) -> list[str]:
    return [_EXEMPLES_VALEURS.get(nom, '') for _, nom in COLONNES_IMPORT_EXPORT[modele_label]]


# ===========================================================================
# Formulaires d'import/export
# ===========================================================================
class ImportFileForm(BootstrapFormMixin, forms.Form):
    fichier = forms.FileField(
        label='Fichier à importer',
        help_text='Formats acceptés : JSON, CSV, XLSX.',
    )
    mode = forms.ChoiceField(
        label='Mode',
        choices=[
            ('valider', 'Valider uniquement (prévisualisation)'),
            ('executer', 'Valider et importer'),
        ],
        initial='valider',
        widget=forms.RadioSelect,
    )


class ExportForm(BootstrapFormMixin, forms.Form):
    format = forms.ChoiceField(
        label='Format',
        choices=[('csv', 'CSV'), ('xlsx', 'Excel (XLSX)')],
        initial='csv',
    )


# ===========================================================================
# Import Patient — avec gestion souple du fokontany
# ===========================================================================

class PatientImportForm(BootstrapFormMixin, forms.ModelForm):
    numero_patient = forms.CharField(
        required=False,     # ← à ajouter
        widget=forms.TextInput(),
    )
    fokontany_libre = forms.CharField(required=False, widget=forms.TextInput())

    class Meta:
        model = Patient
        fields = [
            'numero_patient', 'nom', 'prenom', 'genre', 'date_naissance',
            'lieu_naissance', 'adresse_exacte', 'commune',
            'fokontany', 'fokontany_libre', 'telephone', 'groupe_sanguin',
        ]

    def clean_numero_patient(self):
        val = (self.cleaned_data.get('numero_patient') or '').strip()
        if not val:
            return ''
        # Unicité manuelle (car on n'a pas d'instance à exclure à l'import)
        if Patient.all_objects.filter(numero_patient=val).exists():
            raise ValidationError("Ce numéro patient est déjà utilisé.")
        return val

    def clean(self):
        cleaned = super().clean()
        self.instance._forcer_incoherence = True
        return cleaned
    

class PersonneContacterImportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = PersonneContacter
        fields = ['patient', 'nom', 'prenom', 'relation', 'qualite', 'telephone', 'adresse', 'principal']


class DocumentPatientImportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = DocumentPatient
        fields = ['patient', 'titre', 'contexte', 'statut', 'description']
    

