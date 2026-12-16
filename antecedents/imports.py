"""Import/export pour le module M05 — aligné sur le moteur du socle (core.imports)."""
from django import forms
from django.core.exceptions import ValidationError

from core.forms import BootstrapFormMixin
from patients.models import Patient
from utilisateur.models import Utilisateur

from .models import (
    AntecedentMedical, AntecedentChirurgical,
    AntecedentFamilial, MaladieChronique, Allergie,
)
from .constants import TARES_FAMILIALES_CHOICES

# ---------------------------------------------------------------------------
# FK_CONFIG
# ---------------------------------------------------------------------------
FK_CONFIG = {
    'AntecedentMedical': {
        'patient_numero': ('patient', Patient, 'numero_patient'),
        'cree_par_email': ('cree_par', Utilisateur, 'email'),
    },
    'AntecedentChirurgical': {
        'patient_numero': ('patient', Patient, 'numero_patient'),
        'cree_par_email': ('cree_par', Utilisateur, 'email'),
    },
    'AntecedentFamilial': {
        'patient_numero': ('patient', Patient, 'numero_patient'),
        'cree_par_email': ('cree_par', Utilisateur, 'email'),
    },
    'MaladieChronique': {
        'patient_numero': ('patient', Patient, 'numero_patient'),
    },
    'Allergie': {
        'patient_numero': ('patient', Patient, 'numero_patient'),
        'cree_par_email': ('cree_par', Utilisateur, 'email'),
    },
}

# ---------------------------------------------------------------------------
# COLONNES_IMPORT_EXPORT
# ---------------------------------------------------------------------------
COLONNES_IMPORT_EXPORT = {
    'AntecedentMedical': [
        ('patient__numero_patient', 'patient_numero'),
        ('contexte', 'contexte'),
        ('date_periode', 'date_periode'),
        ('date_approximatif', 'date_approximatif'),
        ('duree', 'duree'),
        ('traitement_recu', 'traitement_recu'),
        ('cree_par__email', 'cree_par_email'),
    ],
    'AntecedentChirurgical': [
        ('patient__numero_patient', 'patient_numero'),
        ('contexte', 'contexte'),
        ('indication', 'indication'),
        ('date_periode', 'date_periode'),
        ('date_approximatif', 'date_approximatif'),
        ('duree', 'duree'),
        ('complications', 'complications'),
        ('cree_par__email', 'cree_par_email'),
    ],
    'AntecedentFamilial': [
        ('patient__numero_patient', 'patient_numero'),
        ('rang_fratrie', 'rang_fratrie'),
        ('etat_sante_ascendant_maternel', 'etat_sante_ascendant_maternel'),
        ('etat_sante_ascendant_paternel', 'etat_sante_ascendant_paternel'),
        ('etat_sante_collateraux', 'etat_sante_collateraux'),
        ('tares_familiales', 'tares_familiales'),
        ('cree_par__email', 'cree_par_email'),
    ],
    'MaladieChronique': [
        ('patient__numero_patient', 'patient_numero'),
        ('pathologie', 'pathologie'),
        ('traitement', 'traitement'),
        ('medecin_traitant', 'medecin_traitant'),
        ('connu_depuis', 'connu_depuis'),
        ('observations', 'observations'),
    ],
    'Allergie': [
        ('patient__numero_patient', 'patient_numero'),
        ('allergene', 'allergene'),
        ('classification', 'classification'),
        ('type_reaction', 'type_reaction'),
        ('manifestations', 'manifestations'),
        ('gravite', 'gravite'),
        ('date_decouverte', 'date_decouverte'),
        ('statut', 'statut'),
        ('observations', 'observations'),
        ('cree_par__email', 'cree_par_email'),
    ],
}

ORDRE_EXPORT = {
    'AntecedentMedical': ('patient__numero_patient', '-date_periode'),
    'AntecedentChirurgical': ('patient__numero_patient', '-date_periode'),
    'AntecedentFamilial': ('patient__numero_patient',),
    'MaladieChronique': ('patient__numero_patient', 'pathologie'),
    'Allergie': ('patient__numero_patient', 'allergene'),
}


_EXEMPLES = {
    'patient_numero': 'PAT-2026-000001',
    'contexte': 'Paludisme à répétition',
    'date_periode': '2020-03-15',
    'date_approximatif': 'false',
    'duree': '3 semaines',
    'traitement_recu': 'Antipaludéen',
    'indication': 'Appendicite',
    'complications': '',
    'rang_fratrie': '2e',
    'etat_sante_ascendant_maternel': 'Mère hypertendue',
    'etat_sante_ascendant_paternel': 'Père diabétique',
    'etat_sante_collateraux': 'Frère asthmatique',
    'tares_familiales': 'diabete;hypertension',
    'pathologie': 'Diabète type 2',
    'traitement': 'Metformine',
    'medecin_traitant': 'Dr Rakoto',
    'connu_depuis': '2018-01-01',
    'observations': '',
    'allergene': 'Pénicilline',
    'classification': 'medicamenteuse',
    'type_reaction': 'Urticaire',
    'manifestations': 'Éruption cutanée',
    'gravite': 'moderee',
    'date_decouverte': '2015-06-10',
    'statut': 'actif',
    'cree_par_email': '',
}


def exemple_ligne_pour(modele_label: str) -> list[str]:
    return [_EXEMPLES.get(nom, '') for _, nom in COLONNES_IMPORT_EXPORT[modele_label]]


# ---------------------------------------------------------------------------
# Formulaires d'import
# ---------------------------------------------------------------------------
class _BaseImportForm(BootstrapFormMixin, forms.ModelForm):
    cree_par = forms.ModelChoiceField(
        queryset=Utilisateur.objects.all(),
        required=False,
        label='Créé par',
    )
    date_periode = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date'}))


class AntecedentMedicalImportForm(_BaseImportForm):
    class Meta:
        model = AntecedentMedical
        fields = [
            'patient', 'contexte', 'date_periode', 'date_approximatif',
            'duree', 'traitement_recu', 'cree_par',
        ]


class AntecedentChirurgicalImportForm(_BaseImportForm):
    class Meta:
        model = AntecedentChirurgical
        fields = [
            'patient', 'contexte', 'indication', 'date_periode',
            'date_approximatif', 'duree', 'complications', 'cree_par',
        ]


class AntecedentFamilialImportForm(_BaseImportForm):
    tares_familiales = forms.CharField(required=False)

    class Meta:
        model = AntecedentFamilial
        fields = [
            'patient', 'rang_fratrie',
            'etat_sante_ascendant_maternel',
            'etat_sante_ascendant_paternel',
            'etat_sante_collateraux',
            'cree_par',
        ]

    def clean_tares_familiales(self):
        val = (self.cleaned_data.get('tares_familiales') or '').strip()
        if not val:
            return []
        codes = [c.strip() for c in val.replace(',', ';').split(';') if c.strip()]
        valides = {c[0] for c in TARES_FAMILIALES_CHOICES}
        invalides = [c for c in codes if c not in valides]
        if invalides:
            raise ValidationError(
                f"Tares inconnues : {', '.join(invalides)}. "
                f"Valeurs autorisées : {', '.join(sorted(valides))}."
            )
        return codes

class MaladieChroniqueImportForm(_BaseImportForm):
    connu_depuis = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date'}))

    class Meta:
        model = MaladieChronique
        fields = [
            'patient', 'pathologie', 'traitement', 'medecin_traitant',
            'connu_depuis', 'observations',
        ]


class AllergieImportForm(_BaseImportForm):
    date_decouverte = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date'}))

    class Meta:
        model = Allergie
        fields = [
            'patient', 'allergene', 'classification', 'type_reaction',
            'manifestations', 'gravite', 'date_decouverte', 'statut',
            'observations', 'cree_par',
        ]

    def clean(self):
        cleaned = super().clean()
        if cleaned.get('statut') == 'actif' and cleaned.get('patient') and cleaned.get('allergene'):
            if Allergie.all_objects.filter(
                patient=cleaned['patient'],
                allergene__iexact=cleaned['allergene'],
                statut='actif',
            ).exists():
                raise ValidationError(
                    "Allergie active déjà existante pour ce patient/allergène."
                )
        return cleaned
    

# ---------------------------------------------------------------------------
# Export spécifique : normalise tares_familiales (liste → 'code1;code2')
# pour garantir le round-trip avec l'import (qui fait split(';')).
# ---------------------------------------------------------------------------
def exporter_lignes_antecedents(queryset, colonnes, nom_modele):
    """
    Wrapper d'exporter_lignes qui normalise les champs spécifiques au module :
    - tares_familiales : liste JSON → 'code1;code2;code3'
    """
    from core.imports import exporter_lignes

    lignes = exporter_lignes(queryset, colonnes)
    if nom_modele == 'AntecedentFamilial':
        for ligne in lignes:
            val = ligne.get('tares_familiales')
            if isinstance(val, list):
                ligne['tares_familiales'] = ';'.join(str(x) for x in val)
            elif isinstance(val, str) and val.startswith('['):
                # SQLite peut renvoyer la chaîne JSON brute
                import json as _json
                try:
                    parsed = _json.loads(val)
                    if isinstance(parsed, list):
                        ligne['tares_familiales'] = ';'.join(str(x) for x in parsed)
                except _json.JSONDecodeError:
                    pass  # on laisse tel quel
            elif val in (None, ''):
                ligne['tares_familiales'] = ''
    return lignes


