"""
Formulaires M11 — actes.
"""
from django import forms
from django.core.exceptions import ValidationError

from core.forms import BootstrapFormMixin, make_inline_formset
from patients.models import Patient

from .models import Administration, ExamenPrescription, Prescription, PrescriptionItem


# ╔════════════════════════════════════════════════════════════╗
# ║  PRESCRIPTION                                              ║
# ╚════════════════════════════════════════════════════════════╝

class PrescriptionForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Prescription
        fields = [
            'patient', 'episode_atu', 'hospitalisation',
            'version', 'type_ajustement', 'motif_ajustement',
            'date_heure', 'id_prescripteur',
            'but', 'symptomatique', 'etiologique',
            'surveillance', 'notes_cliniques',
        ]
        widgets = {
            'date_heure': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'motif_ajustement': forms.Textarea(attrs={'rows': 2}),
            'but': forms.Textarea(attrs={'rows': 2}),
            'surveillance': forms.Textarea(attrs={'rows': 2}),
            'notes_cliniques': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['patient'].queryset = Patient.objects.order_by('nom', 'prenom')

    def clean(self):
        cleaned = super().clean()
        episode = cleaned.get('episode_atu')
        hosp = cleaned.get('hospitalisation')
        if bool(episode) == bool(hosp):
            raise ValidationError(
                "Renseigner exactement l'un des deux champs : épisode ATU ou hospitalisation."
            )
        return cleaned


class PrescriptionItemForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = PrescriptionItem
        fields = [
            'prescription', 'type', 'nom', 'forme_galenique', 'dosage',
            'administration_route', 'frequence', 'duree', 'quantite',
            'date_debut', 'date_fin', 'instructions', 'administre',
        ]
        widgets = {
            'date_debut': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'date_fin': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'instructions': forms.Textarea(attrs={'rows': 2}),
        }


class AdministrationForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Administration
        fields = ['prescription_item', 'date_administration', 'id_professionnel', 'notes']
        widgets = {
            'date_administration': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }


# ╔════════════════════════════════════════════════════════════╗
# ║  EXAMEN PRESCRIPTION                                       ║
# ╚════════════════════════════════════════════════════════════╝

class ExamenPrescriptionForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = ExamenPrescription
        fields = [
            'patient', 'episode_atu', 'hospitalisation',
            'type_examen', 'nom_examen', 'nom_examen_autre', 'motif',
            'date_heure_prescription', 'id_prescripteur', 'service_destinataire', 'statut',
            'resultat', 'unite', 'valeurs_reference',
            'date_realisation', 'date_validation', 'id_professionnel_validateur',
            'interpretation', 'conclusion', 'document_associe',
        ]
        widgets = {
            'date_heure_prescription': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'date_realisation': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'date_validation': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'motif': forms.Textarea(attrs={'rows': 2}),
            'resultat': forms.Textarea(attrs={'rows': 3}),
            'interpretation': forms.Textarea(attrs={'rows': 2}),
            'conclusion': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['patient'].queryset = Patient.objects.order_by('nom', 'prenom')

    def clean(self):
        cleaned = super().clean()
        episode = cleaned.get('episode_atu')
        hosp = cleaned.get('hospitalisation')
        if bool(episode) == bool(hosp):
            raise ValidationError(
                "Renseigner exactement l'un des deux champs : épisode ATU ou hospitalisation."
            )
        return cleaned


# ╔════════════════════════════════════════════════════════════╗
# ║  INLINES                                                   ║
# ╚════════════════════════════════════════════════════════════╝

PrescriptionItemInlineFormSet = make_inline_formset(
    parent_model=Prescription, child_model=PrescriptionItem,
    child_fields=['type', 'nom', 'forme_galenique', 'dosage',
                  'administration_route', 'frequence', 'duree',
                  'quantite', 'date_debut', 'date_fin', 'instructions', 'administre'],
    extra=1,
)

AdministrationInlineFormSet = make_inline_formset(
    parent_model=PrescriptionItem, child_model=Administration,
    child_fields=['date_administration', 'id_professionnel', 'notes'],
    extra=1,
)


# ╔════════════════════════════════════════════════════════════╗
# ║  IMPORT / EXPORT — source de vérité                        ║
# ╚════════════════════════════════════════════════════════════╝

FK_CONFIG = {
    'Prescription': {
        'patient_numero': ('patient', Patient, 'numero_patient'),
        'episode_atu_id': ('episode_atu', 'parcours.EpisodeATU', 'id'),
        'hospitalisation_id': ('hospitalisation', 'parcours.Hospitalisation', 'id'),
    },
    'PrescriptionItem': {
        'prescription_id': ('prescription', Prescription, 'id'),
    },
    'Administration': {
        'prescription_item_id': ('prescription_item', PrescriptionItem, 'id'),
    },
    'ExamenPrescription': {
        'patient_numero': ('patient', Patient, 'numero_patient'),
        'episode_atu_id': ('episode_atu', 'parcours.EpisodeATU', 'id'),
        'hospitalisation_id': ('hospitalisation', 'parcours.Hospitalisation', 'id'),
    },
}

# ⚠️ Les FK `episode_atu` et `hospitalisation` pointent vers des apps externes.
# Le moteur `resoudre_fk_par_code` du socle attend un *modèle* (classe), pas
# un lazy string. Pour éviter d'importer `parcours` dans `actes/forms.py`
# (dépendance circulaire au chargement), nous les laissons hors FK_CONFIG
# par défaut — les tests d'import M11 n'incluent pas ces FK.
# Pour les activer, résoudre en lazy via `apps.get_model('parcours', 'EpisodeATU')`.

COLONNES_IMPORT_EXPORT = {
    'Prescription': [
        ('patient__numero_patient', 'patient_numero'),
        ('version', 'version'),
        ('type_ajustement', 'type_ajustement'),
        ('motif_ajustement', 'motif_ajustement'),
        ('date_heure', 'date_heure'),
        ('but', 'but'),
        ('symptomatique', 'symptomatique'),
        ('etiologique', 'etiologique'),
        ('surveillance', 'surveillance'),
        ('notes_cliniques', 'notes_cliniques'),
    ],
    'PrescriptionItem': [
        ('prescription__id', 'prescription_id'),
        ('type', 'type'),
        ('nom', 'nom'),
        ('forme_galenique', 'forme_galenique'),
        ('dosage', 'dosage'),
        ('administration_route', 'administration_route'),
        ('frequence', 'frequence'),
        ('duree', 'duree'),
        ('quantite', 'quantite'),
        ('administre', 'administre'),
    ],
    'Administration': [
        ('prescription_item__id', 'prescription_item_id'),
        ('date_administration', 'date_administration'),
        ('notes', 'notes'),
    ],
    'ExamenPrescription': [
        ('patient__numero_patient', 'patient_numero'),
        ('type_examen', 'type_examen'),
        ('nom_examen', 'nom_examen'),
        ('nom_examen_autre', 'nom_examen_autre'),
        ('motif', 'motif'),
        ('date_heure_prescription', 'date_heure_prescription'),
        ('service_destinataire', 'service_destinataire'),
        ('statut', 'statut'),
        ('resultat', 'resultat'),
        ('unite', 'unite'),
        ('valeurs_reference', 'valeurs_reference'),
        ('date_realisation', 'date_realisation'),
        ('date_validation', 'date_validation'),
        ('interpretation', 'interpretation'),
        ('conclusion', 'conclusion'),
    ],
}

ORDRE_EXPORT = {
    'Prescription': ('patient__numero_patient', '-date_heure'),
    'PrescriptionItem': ('prescription__id', 'nom'),
    'Administration': ('prescription_item__id', '-date_administration'),
    'ExamenPrescription': ('patient__numero_patient', '-date_heure_prescription'),
}

_EXEMPLES_VALEURS = {
    'patient_numero': 'PAT-2026-000001',
    'prescription_id': '<uuid>',
    'prescription_item_id': '<uuid>',
    'version': '1',
    'type_ajustement': 'initial',
    'motif_ajustement': '',
    'date_heure': '2026-03-15 11:00',
    'but': 'Traiter le paludisme',
    'symptomatique': 'true',
    'etiologique': 'true',
    'surveillance': 'T° toutes les 4h',
    'notes_cliniques': '',
    'type': 'medicament',
    'nom': 'Artéméther-Luméfantrine',
    'forme_galenique': 'comprime',
    'dosage': '20/120 mg',
    'administration_route': 'orale',
    'frequence': '2x/j',
    'duree': '3 jours',
    'quantite': '6 comprimés',
    'administre': 'false',
    'date_administration': '2026-03-15 12:00',
    'notes': '',
    'type_examen': 'biologie',
    'nom_examen': 'Goutte épaisse',
    'nom_examen_autre': '',
    'motif': 'Suspicion paludisme',
    'date_heure_prescription': '2026-03-15 10:45',
    'service_destinataire': 'Laboratoire',
    'statut': 'prescrit',
    'resultat': '',
    'unite': '',
    'valeurs_reference': '',
    'date_realisation': '',
    'date_validation': '',
    'interpretation': '',
    'conclusion': '',
}


def exemple_ligne_pour(modele_label: str) -> list[str]:
    return [_EXEMPLES_VALEURS.get(nom, '') for _, nom in COLONNES_IMPORT_EXPORT[modele_label]]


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


class PrescriptionImportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Prescription
        fields = [
            'patient', 'episode_atu', 'hospitalisation',
            'version', 'type_ajustement', 'motif_ajustement',
            'date_heure', 'but', 'symptomatique', 'etiologique',
            'surveillance', 'notes_cliniques',
        ]


class PrescriptionItemImportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = PrescriptionItem
        fields = [
            'prescription', 'type', 'nom', 'forme_galenique', 'dosage',
            'administration_route', 'frequence', 'duree', 'quantite', 'administre',
        ]


class AdministrationImportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Administration
        fields = ['prescription_item', 'date_administration', 'notes']


class ExamenPrescriptionImportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = ExamenPrescription
        fields = [
            'patient', 'episode_atu', 'hospitalisation',
            'type_examen', 'nom_examen', 'nom_examen_autre', 'motif',
            'date_heure_prescription', 'service_destinataire', 'statut',
            'resultat', 'unite', 'valeurs_reference',
            'date_realisation', 'date_validation',
            'interpretation', 'conclusion',
        ]



