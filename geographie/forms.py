from django import forms

from core.forms import BootstrapFormMixin, make_inline_formset
from .models import Province, Region, District, Commune, Fokontany


# ---------------------------------------------------------------------------
# Formulaires principaux
# ---------------------------------------------------------------------------
class ProvinceForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Province
        fields = ['code', 'nom']
        widgets = {
            'code': forms.TextInput(attrs={'placeholder': 'ex. T'}),
            'nom': forms.TextInput(attrs={'placeholder': 'ex. Antananarivo'}),
        }


class RegionForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Region
        fields = ['province', 'code', 'nom']
        widgets = {
            'code': forms.TextInput(attrs={'placeholder': 'ex. ANL'}),
            'nom': forms.TextInput(attrs={'placeholder': 'ex. Analamanga'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['province'].queryset = Province.objects.order_by('nom')


class DistrictForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = District
        fields = ['region', 'code', 'nom']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['region'].queryset = Region.objects.select_related('province').order_by('nom')


class CommuneForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Commune
        fields = ['district', 'code', 'nom']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['district'].queryset = (
            District.objects.select_related('region__province').order_by('nom')
        )


class FokontanyForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Fokontany
        fields = ['commune', 'code', 'nom']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['commune'].queryset = (
            Commune.objects.select_related('district__region__province').order_by('nom')
        )


# ---------------------------------------------------------------------------
# Inlines (formSets) — utilisés dans les vues Create/Update
# ---------------------------------------------------------------------------
RegionInlineFormSet = make_inline_formset(
    parent_model=Province,
    child_model=Region,
    child_fields=['code', 'nom'],
    extra=1,
)

DistrictInlineFormSet = make_inline_formset(
    parent_model=Region,
    child_model=District,
    child_fields=['code', 'nom'],
    extra=1,
)

CommuneInlineFormSet = make_inline_formset(
    parent_model=District,
    child_model=Commune,
    child_fields=['code', 'nom'],
    extra=1,
)

FokontanyInlineFormSet = make_inline_formset(
    parent_model=Commune,
    child_model=Fokontany,
    child_fields=['code', 'nom'],
    extra=1,
)


# ---------------------------------------------------------------------------
# Formulaires d'import (fichier)
# ---------------------------------------------------------------------------
class ImportFileForm(BootstrapFormMixin, forms.Form):
    FORMATS = (
        ('.json', 'JSON'),
        ('.csv', 'CSV'),
        ('.xlsx', 'Excel (XLSX)'),
    )
    fichier = forms.FileField(
        label='Fichier à importer',
        help_text='Formats acceptés : JSON, CSV, XLSX. La première ligne (CSV/Excel) doit contenir les en-têtes.',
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


# ---------------------------------------------------------------------------
# Configs FK pour la résolution par code (import)
# ---------------------------------------------------------------------------
FK_CONFIG = {
    'Province': {},
    'Region': {'province_code': ('province', Province, 'code')},
    'District': {'region_code': ('region', Region, 'code')},
    'Commune': {'district_code': ('district', District, 'code')},
    'Fokontany': {'commune_code': ('commune', Commune, 'code')},
}


# ---------------------------------------------------------------------------
# Formulaire d'export
# ---------------------------------------------------------------------------
class ExportForm(BootstrapFormMixin, forms.Form):
    format = forms.ChoiceField(
        label='Format',
        choices=[('csv', 'CSV'), ('xlsx', 'Excel (XLSX)')],
        initial='csv',
    )


# ---------------------------------------------------------------------------
# Source de vérité pour l'import ET l'export.
# Format : {modele_label: [(chemin_orm, nom_colonne), ...]}
# L'ordre est significatif : il définit l'ordre des colonnes dans le CSV/XLSX.
# ---------------------------------------------------------------------------
COLONNES_IMPORT_EXPORT = {
    'Province': [
        ('code', 'code'),
        ('nom', 'nom'),
    ],
    'Region': [
        ('province__code', 'province_code'),
        ('code', 'code'),
        ('nom', 'nom'),
    ],
    'District': [
        ('region__code', 'region_code'),
        ('code', 'code'),
        ('nom', 'nom'),
    ],
    'Commune': [
        ('district__code', 'district_code'),
        ('code', 'code'),
        ('nom', 'nom'),
    ],
    'Fokontany': [
        ('commune__code', 'commune_code'),
        ('code', 'code'),
        ('nom', 'nom'),
    ],
}


# ---------------------------------------------------------------------------
# Ordre de tri pour l'export (parent d'abord, puis nom)
# ---------------------------------------------------------------------------
ORDRE_EXPORT = {
    'Province': None,               # tri simple par 'nom'
    'Region': 'province__code',
    'District': 'region__code',
    'Commune': 'district__code',
    'Fokontany': 'commune__code',
}


# ---------------------------------------------------------------------------
# Exemples pour la documentation d'import (dérivés des colonnes)
# ---------------------------------------------------------------------------
_EXEMPLES_VALEURS = {
    'code': 'CODE',
    'nom': 'Nom de l\'élément',
    'province_code': 'T',
    'region_code': 'ANL',
    'district_code': 'ANT-AT',
    'commune_code': 'AMB',
}


def exemple_ligne_pour(modele_label: str) -> list[str]:
    """Génère une ligne d'exemple à partir des colonnes déclarées."""
    return [
        _EXEMPLES_VALEURS.get(nom, '')
        for _, nom in COLONNES_IMPORT_EXPORT[modele_label]
    ]
    
