from django import forms

from core.forms import BootstrapFormMixin
from .models import DroitAcces
from .constants import PORTEE_CHOICES
from utilisateur.models import Profil
from referentiels.models import Module, Action


# ===========================================================================
# Formulaire principal
# ===========================================================================
class DroitAccesForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = DroitAcces
        fields = ['profil', 'module', 'action', 'autorise', 'portee']
        widgets = {
            'profil': forms.Select(),
            'module': forms.Select(),
            'action': forms.Select(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['profil'].queryset = Profil.objects.order_by('libelle')
        self.fields['module'].queryset = Module.objects.order_by('nom')
        self.fields['action'].queryset = Action.objects.order_by('nom')


# ===========================================================================
# Import / Export — source de vérité
# ===========================================================================
FK_CONFIG = {
    'DroitAcces': {
        'profil_code': ('profil', Profil, 'code'),
        'module_code': ('module', Module, 'code'),
        'action_code': ('action', Action, 'code'),
    },
}

COLONNES_IMPORT_EXPORT = {
    'DroitAcces': [
        ('profil__code', 'profil_code'),
        ('module__code', 'module_code'),
        ('action__code', 'action_code'),
        ('autorise', 'autorise'),
        ('portee', 'portee'),
    ],
}

ORDRE_EXPORT = {
    # Tri par profil puis module puis action (ordre naturel pour la matrice)
    'DroitAcces': ('profil__code', 'module__code', 'action__code'),
}


_EXEMPLES_VALEURS = {
    'profil_code': 'medecin',
    'module_code': 'patients',
    'action_code': 'lire',
    'autorise': 'true',
    'portee': 'hopital',
}


def exemple_ligne_pour(modele_label: str) -> list[str]:
    return [_EXEMPLES_VALEURS.get(nom, '') for _, nom in COLONNES_IMPORT_EXPORT[modele_label]]


# ===========================================================================
# Import / Export — formulaires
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
    
