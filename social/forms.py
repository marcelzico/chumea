from django import forms

from core.forms import BootstrapFormMixin
from patients.models import Patient
from .models import Social


class SocialForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Social
        fields = [
            'patient',
            'nom_mere', 'age_mere', 'profession_mere', 'education_mere', 'mere_vivant',
            'nom_pere', 'age_pere', 'profession_pere', 'education_pere', 'pere_vivant',
            'statut_marital', 'type_maison', 'nombre_chambres', 'nombre_personnes', 'cuisine_dehors',
            'eau', 'eau_traitee', 'toilette', 'eclairage', 'combustible',
            'niveau_social', 'observations',
        ]
        widgets = {'observations': forms.Textarea(attrs={'rows': 3})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        qs = Patient.objects.all().order_by('nom', 'prenom')
        if self.instance and self.instance.pk:
            qs = qs.exclude(pk=self.instance.patient_id)
        deja_pris = (
            Social.objects
            .exclude(pk=self.instance.pk if self.instance.pk else None)
            .values_list('patient_id', flat=True)
        )
        qs = qs.exclude(pk__in=deja_pris)
        self.fields['patient'].queryset = qs


class SocialImportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Social
        fields = [
            'patient',
            'nom_mere', 'age_mere', 'profession_mere', 'education_mere', 'mere_vivant',
            'nom_pere', 'age_pere', 'profession_pere', 'education_pere', 'pere_vivant',
            'statut_marital', 'type_maison', 'nombre_chambres', 'nombre_personnes', 'cuisine_dehors',
            'eau', 'eau_traitee', 'toilette', 'eclairage', 'combustible',
            'niveau_social', 'observations',
        ]


FK_CONFIG = {'Social': {'patient_numero': ('patient', Patient, 'numero_patient')}}

COLONNES_IMPORT_EXPORT = {
    'Social': [
        ('patient__numero_patient', 'patient_numero'),
        ('nom_mere', 'nom_mere'), ('age_mere', 'age_mere'),
        ('profession_mere', 'profession_mere'), ('education_mere', 'education_mere'),
        ('mere_vivant', 'mere_vivant'),
        ('nom_pere', 'nom_pere'), ('age_pere', 'age_pere'),
        ('profession_pere', 'profession_pere'), ('education_pere', 'education_pere'),
        ('pere_vivant', 'pere_vivant'),
        ('statut_marital', 'statut_marital'), ('type_maison', 'type_maison'),
        ('nombre_chambres', 'nombre_chambres'), ('nombre_personnes', 'nombre_personnes'),
        ('cuisine_dehors', 'cuisine_dehors'),
        ('eau', 'eau'), ('eau_traitee', 'eau_traitee'),
        ('toilette', 'toilette'), ('eclairage', 'eclairage'), ('combustible', 'combustible'),
        ('niveau_social', 'niveau_social'), ('observations', 'observations'),
    ],
}

ORDRE_EXPORT = {'Social': ('patient__numero_patient',)}


_EXEMPLES_VALEURS = {
    'patient_numero': 'PAT-2026-000001',
    'nom_mere': 'Rasoanaivo', 'age_mere': '28', 'profession_mere': 'Ménagère',
    'education_mere': 'lycee', 'mere_vivant': 'true',
    'nom_pere': 'Rakoto', 'age_pere': '32', 'profession_pere': 'Chauffeur',
    'education_pere': 'college', 'pere_vivant': 'true',
    'statut_marital': 'marie', 'type_maison': 'brique_entier',
    'nombre_chambres': '2', 'nombre_personnes': '5', 'cuisine_dehors': 'true',
    'eau': 'borne', 'eau_traitee': 'true', 'toilette': 'wc_latrine',
    'eclairage': 'electricite', 'combustible': 'charbon',
    'niveau_social': 'moyen', 'observations': '',
}


def exemple_ligne_pour(modele_label: str) -> list[str]:
    return [_EXEMPLES_VALEURS.get(nom, '') for _, nom in COLONNES_IMPORT_EXPORT[modele_label]]


class ImportFileForm(BootstrapFormMixin, forms.Form):
    fichier = forms.FileField(label='Fichier à importer')
    mode = forms.ChoiceField(
        choices=[('valider', 'Valider (prévisualisation)'), ('executer', 'Valider et importer')],
        initial='valider', widget=forms.RadioSelect,
    )


class ExportForm(BootstrapFormMixin, forms.Form):
    format = forms.ChoiceField(choices=[('csv', 'CSV'), ('xlsx', 'XLSX')], initial='csv')
    
    
