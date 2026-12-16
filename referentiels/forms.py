from django import forms

from core.forms import BootstrapFormMixin, make_inline_formset
from .models import (
    Hopital, Service, Chambre, Materiel, NiveauPriorite,
    StatutLit, Module, Action,
)


# ===========================================================================
# Formulaires principaux
# ===========================================================================
class HopitalForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Hopital
        fields = ['code', 'nom', 'adresse', 'telephone', 'email']
        widgets = {
            'code': forms.TextInput(attrs={'placeholder': 'ex. CHUMEA'}),
            'nom': forms.TextInput(attrs={'placeholder': 'CHU Mère-Enfant Ambohomiandra'}),
            'adresse': forms.TextInput(attrs={'placeholder': 'Ambohomiandra, Antananarivo'}),
            'telephone': forms.TextInput(attrs={'placeholder': '+261 20 22 000 00'}),
            'email': forms.EmailInput(attrs={'placeholder': 'contact@chumea.mg'}),
        }


class ServiceForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Service
        fields = ['hopital', 'code', 'nom', 'description']
        widgets = {'code': forms.TextInput(attrs={'placeholder': 'ex. PED'})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['hopital'].queryset = Hopital.objects.order_by('nom')


class ChambreForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Chambre
        fields = ['service', 'numero', 'etage', 'capacite']
        widgets = {
            'numero': forms.TextInput(attrs={'placeholder': 'ex. PED-101'}),
            'capacite': forms.NumberInput(attrs={'min': 1}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['service'].queryset = Service.objects.select_related('hopital').order_by('nom')


class MaterielForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Materiel
        fields = ['code', 'nom', 'description', 'quantite']
        widgets = {'quantite': forms.NumberInput(attrs={'min': 0})}


class NiveauPrioriteForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = NiveauPriorite
        fields = ['code', 'libelle', 'niveau', 'couleur']
        widgets = {'couleur': forms.TextInput(attrs={'type': 'color'})}


class StatutLitForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = StatutLit
        fields = ['code', 'libelle', 'statut']


class ModuleForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Module
        fields = ['code', 'nom', 'description', 'actif']


class ActionForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Action
        fields = ['code', 'nom', 'description']


# ===========================================================================
# Inlines (formSets)
# ===========================================================================
ServiceInlineFormSet = make_inline_formset(
    parent_model=Hopital, child_model=Service,
    child_fields=['code', 'nom'], extra=1,
)

ChambreInlineFormSet = make_inline_formset(
    parent_model=Service, child_model=Chambre,
    child_fields=['numero', 'etage', 'capacite'], extra=1,
)


# ===========================================================================
# Import / Export — source de vérité
# ===========================================================================
FK_CONFIG = {
    'Hopital': {},
    'Service': {'hopital_code': ('hopital', Hopital, 'code')},
    'Chambre': {'service_code': ('service', Service, 'code')},
    'Materiel': {},
    'NiveauPriorite': {},
    'StatutLit': {},
    'Module': {},
    'Action': {},
}


COLONNES_IMPORT_EXPORT = {
    'Hopital': [
        ('code', 'code'),
        ('nom', 'nom'),
        ('adresse', 'adresse'),
        ('telephone', 'telephone'),
        ('email', 'email'),
    ],
    'Service': [
        ('hopital__code', 'hopital_code'),
        ('code', 'code'),
        ('nom', 'nom'),
        ('description', 'description'),
    ],
    'Chambre': [
        ('service__code', 'service_code'),
        ('numero', 'numero'),
        ('etage', 'etage'),
        ('capacite', 'capacite'),
    ],
    'Materiel': [
        ('code', 'code'),
        ('nom', 'nom'),
        ('description', 'description'),
        ('quantite', 'quantite'),
    ],
    'NiveauPriorite': [
        ('code', 'code'),
        ('libelle', 'libelle'),
        ('niveau', 'niveau'),
        ('couleur', 'couleur'),
    ],
    'StatutLit': [
        ('code', 'code'),
        ('libelle', 'libelle'),
        ('statut', 'statut'),
    ],
    'Module': [
        ('code', 'code'),
        ('nom', 'nom'),
        ('description', 'description'),
        ('actif', 'actif'),
    ],
    'Action': [
        ('code', 'code'),
        ('nom', 'nom'),
        ('description', 'description'),
    ],
}


ORDRE_EXPORT = {
    'Hopital': None,
    'Service': 'hopital__code',
    'Chambre': 'service__code',
    'Materiel': None,
    'NiveauPriorite': None,
    'StatutLit': None,
    'Module': None,
    'Action': None,
}


_EXEMPLES_VALEURS = {
    'code': 'CODE',
    'nom': 'Nom',
    'libelle': 'Libellé',
    'description': 'Description',
    'adresse': 'Adresse',
    'telephone': '+261 34 000 0000',
    'email': 'email@exemple.mg',
    'hopital_code': 'CHUMEA',
    'service_code': 'PED',
    'numero': 'PED-101',
    'etage': '1',
    'capacite': '4',
    'quantite': '10',
    'niveau': 'normal',
    'couleur': '#0d6efd',
    'statut': 'libre',
    'age_recommande_mois': '2',
    'obligatoire': 'true',
    'actif': 'true',
}


def exemple_ligne_pour(modele_label: str) -> list[str]:
    return [
        _EXEMPLES_VALEURS.get(nom, '')
        for _, nom in COLONNES_IMPORT_EXPORT[modele_label]
    ]


# ===========================================================================
# Formulaires import/export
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

