"""
Formulaires M10 — parcours (version remaniée).
Pattern socle : BootstrapFormMixin, make_inline_formset,
FK_CONFIG / COLONNES_IMPORT_EXPORT / ORDRE_EXPORT / exemple_ligne_pour.
"""
from django import forms
from django.core.exceptions import ValidationError

from core.forms import BootstrapFormMixin, make_inline_formset
from referentiels.models import Chambre, Service, StatutLit
from patients.models import Patient
from consultations.models import Visite

from .models import (
    Admission, Deces, EpisodeATU, Hospitalisation,
    Lit, MouvementPatient, Sortie, Unite,
)


# ╔════════════════════════════════════════════════════════════╗
# ║  UNITE                                                     ║
# ╚════════════════════════════════════════════════════════════╝

class UniteForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Unite
        fields = ['service', 'nom', 'code', 'description']
        widgets = {'description': forms.Textarea(attrs={'rows': 2})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['service'].queryset = Service.objects.order_by('nom')


# ╔════════════════════════════════════════════════════════════╗
# ║  EPISODE ATU                                               ║
# ╚════════════════════════════════════════════════════════════╝

class EpisodeATUForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = EpisodeATU
        fields = [
            'visite', 'patient_anonyme',
            'date_heure_arrivee', 'mode_arrivee', 'triage',
            'statut_episode', 'duree',
            'raison', 'action', 'decision',
            'enregistrement',
        ]
        widgets = {
            'date_heure_arrivee': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'raison': forms.Textarea(attrs={'rows': 3}),
            'action': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['visite'].queryset = (
            Visite.objects.select_related('patient').order_by('-date', '-heure_debut')
        )
        self.fields['visite'].required = False

    def clean(self):
        cleaned = super().clean()
        anonyme = cleaned.get('patient_anonyme', False)
        visite = cleaned.get('visite')
        if not anonyme and not visite:
            raise ValidationError(
                "Renseignez une visite OU cochez « Patient(e) non enregistré(e) »."
            )
        return cleaned


# ╔════════════════════════════════════════════════════════════╗
# ║  ADMISSION                                                 ║
# ╚════════════════════════════════════════════════════════════╝

class AdmissionForm(BootstrapFormMixin, forms.ModelForm):
    numero_admission = forms.CharField(
        label='Numéro admission', required=False,
        help_text='Laisser vide pour génération automatique.',
        widget=forms.TextInput(attrs={'placeholder': 'ADM-2026-000001'}),
    )

    class Meta:
        model = Admission
        fields = [
            'numero_admission', 'patient', 'episode_atu', # Il manque encore le champ 'visite'
            'date_heure_admission',
            'service', 'unite', 'motif_admission',
            'type_admission',
            'id_medecin_demandeur', 'id_utilisateur_enregistreur',
        ]
        widgets = {
            'date_heure_admission': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'motif_admission': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['patient'].queryset = Patient.objects.order_by('nom', 'prenom')
        self.fields['service'].queryset = Service.objects.order_by('nom')
        self.fields['unite'].queryset = Unite.objects.select_related('service').order_by('service__nom', 'nom')
        self.fields['episode_atu'].required = False
        if self.instance and self.instance.pk:
            self.fields['numero_admission'].initial = self.instance.numero_admission

    def clean_numero_admission(self):
        val = (self.cleaned_data.get('numero_admission') or '').strip()
        if not val:
            return ''
        qs = Admission.all_objects.filter(numero_admission=val)
        if self.instance and self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise ValidationError("Ce numéro d'admission est déjà utilisé.")
        return val


# ╔════════════════════════════════════════════════════════════╗
# ║  HOSPITALISATION                                           ║
# ╚════════════════════════════════════════════════════════════╝

class HospitalisationForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Hospitalisation
        fields = [
            'admission', 'patient', 'date_heure_entree',
            'service', 'chambre', 'lit', 'unite',
            'motif_hospitalisation', 'diagnostic_admission',
            'id_medecin_responsable', 'id_utilisateur_validateur',
        ]
        widgets = {
            'date_heure_entree': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'motif_hospitalisation': forms.Textarea(attrs={'rows': 3}),
            'diagnostic_admission': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['patient'].queryset = Patient.objects.order_by('nom', 'prenom')
        self.fields['service'].queryset = Service.objects.order_by('nom')
        self.fields['chambre'].queryset = Chambre.objects.select_related('service').order_by('service__nom', 'numero')
        self.fields['lit'].queryset = (
            Lit.objects.select_related('service', 'chambre')
            .order_by('service__nom', 'numero_lit')
        )
        self.fields['unite'].queryset = Unite.objects.select_related('service').order_by('service__nom', 'nom')

    def clean(self):
        cleaned = super().clean()
        admission = cleaned.get('admission')
        if admission and not self.instance.pk:
            qs = Hospitalisation.objects.filter(
                admission=admission, date_heure_sortie__isnull=True,
            )
            if qs.exists():
                raise ValidationError(
                    "Cette admission a déjà une hospitalisation active. "
                    "Clôturez-la avant d'en créer une nouvelle."
                )
        return cleaned


# ╔════════════════════════════════════════════════════════════╗
# ║  LIT                                                       ║
# ╚════════════════════════════════════════════════════════════╝

class LitForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Lit
        fields = ['service', 'chambre', 'numero_lit', 'statut']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['service'].queryset = Service.objects.order_by('nom')
        self.fields['chambre'].queryset = Chambre.objects.select_related('service').order_by('service__nom', 'numero')
        self.fields['statut'].queryset = StatutLit.objects.order_by('libelle')


# ╔════════════════════════════════════════════════════════════╗
# ║  MOUVEMENT PATIENT                                         ║
# ╚════════════════════════════════════════════════════════════╝

class MouvementPatientForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = MouvementPatient
        fields = [
            'hospitalisation', 'type_mouvement',
            'ancien_service', 'ancienne_unite', 'ancienne_chambre', 'ancien_lit',
            'nouveau_service', 'nouvelle_unite', 'nouvelle_chambre', 'nouveau_lit',
            'motif', 'date_heure', 'id_utilisateur',
        ]
        widgets = {
            'date_heure': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'motif': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['hospitalisation'].queryset = (
            Hospitalisation.objects.filter(date_heure_sortie__isnull=True)
            .select_related('patient')
        )
        for f in ('ancien_service', 'nouveau_service'):
            self.fields[f].queryset = Service.objects.order_by('nom')
        for f in ('ancienne_unite', 'nouvelle_unite'):
            self.fields[f].queryset = Unite.objects.select_related('service').order_by('service__nom', 'nom')
        for f in ('ancienne_chambre', 'nouvelle_chambre'):
            self.fields[f].queryset = Chambre.objects.select_related('service').order_by('service__nom', 'numero')
        for f in ('ancien_lit', 'nouveau_lit'):
            self.fields[f].queryset = Lit.objects.select_related('service').order_by('service__nom', 'numero_lit')


# ╔════════════════════════════════════════════════════════════╗
# ║  SORTIE                                                    ║
# ╚════════════════════════════════════════════════════════════╝

class SortieForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Sortie
        fields = [
            'patient', 'hospitalisation', 'admission',
            'type_sortie', 'motif', 'note', 'diagnostic',
            'date_heure', 'id_medecin', 'engagement',
            'service_destinataire', 'document',
        ]
        widgets = {
            'date_heure': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'motif': forms.Textarea(attrs={'rows': 2}),
            'note': forms.Textarea(attrs={'rows': 2}),
            'diagnostic': forms.Textarea(attrs={'rows': 2}),
            'engagement': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['patient'].queryset = Patient.objects.order_by('nom', 'prenom')
        self.fields['hospitalisation'].queryset = (
            Hospitalisation.objects.filter(date_heure_sortie__isnull=True)
            .select_related('patient')
        )
        self.fields['hospitalisation'].required = False
        self.fields['admission'].required = False
        self.fields['service_destinataire'].queryset = Service.objects.order_by('nom')


# ╔════════════════════════════════════════════════════════════╗
# ║  DÉCÈS                                                     ║
# ╚════════════════════════════════════════════════════════════╝

class DecesForm(BootstrapFormMixin, forms.ModelForm):
    manoeuvres_choisies = forms.MultipleChoiceField(
        choices=[], required=False,
        widget=forms.CheckboxSelectMultiple,
        label='Manœuvres de réanimation effectuées',
    )

    class Meta:
        model = Deces
        fields = [
            'patient', 'episode_atu', 'hospitalisation',
            'date_heure_deces',
            'cause_directe', 'cause_initiale', 'cause_associee', 'type_cause',
            'manoeuvres_choisies', 'manoeuvres_reanimation', 'duree_reanimation',
            'autopsie_demandee', 'autopsie_realisee', 'certificat_etabli',
            'id_medecin_constat', 'id_medecin_certificateur',
            'observations', 'enregistrement',
        ]
        widgets = {
            'date_heure_deces': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
            'cause_directe': forms.Textarea(attrs={'rows': 2}),
            'cause_initiale': forms.Textarea(attrs={'rows': 2}),
            'cause_associee': forms.Textarea(attrs={'rows': 2}),
            'manoeuvres_reanimation': forms.Textarea(attrs={'rows': 3}),
            'observations': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from .constants import MANOEUVRE_REANIMATION_CHOICES
        self.fields['manoeuvres_choisies'].choices = MANOEUVRE_REANIMATION_CHOICES
        self.fields['patient'].queryset = Patient.objects.order_by('nom', 'prenom')
        self.fields['episode_atu'].required = False
        self.fields['hospitalisation'].required = False
        if self.instance and self.instance.pk:
            self.fields['manoeuvres_choisies'].initial = self.instance.manoeuvres_choisies or []

    def clean(self):
        cleaned = super().clean()
        if not cleaned.get('episode_atu') and not cleaned.get('hospitalisation'):
            raise ValidationError(
                "Un décès doit être lié à un épisode ATU ou à une hospitalisation."
            )
        return cleaned


# ╔════════════════════════════════════════════════════════════╗
# ║  INLINES                                                   ║
# ╚════════════════════════════════════════════════════════════╝

HospitalisationInlineFormSet = make_inline_formset(
    parent_model=Admission, child_model=Hospitalisation,
    child_fields=['date_heure_entree', 'service', 'lit', 'date_heure_sortie'],
    extra=0,
)

MouvementPatientInlineFormSet = make_inline_formset(
    parent_model=Hospitalisation, child_model=MouvementPatient,
    child_fields=['type_mouvement', 'ancien_lit', 'nouveau_lit', 'motif', 'date_heure'],
    extra=0,
)


# ╔════════════════════════════════════════════════════════════╗
# ║  IMPORT / EXPORT — source de vérité                        ║
# ╚════════════════════════════════════════════════════════════╝

FK_CONFIG = {
    'Unite': {
        'service_code': ('service', Service, 'code'),
    },
    'EpisodeATU': {
        'visite_id': ('visite', Visite, 'id'),
    },
    'Admission': {
        'patient_numero': ('patient', Patient, 'numero_patient'),
        'episode_atu_id': ('episode_atu', EpisodeATU, 'id'),
        'service_code': ('service', Service, 'code'),
        'unite_nom': ('unite', Unite, 'nom'),
    },
    'Hospitalisation': {
        'admission_id': ('admission', Admission, 'id'),
        'patient_numero': ('patient', Patient, 'numero_patient'),
        'service_code': ('service', Service, 'code'),
        'unite_nom': ('unite', Unite, 'nom'),
        'lit_numero': ('lit', Lit, 'numero_lit'),
    },
    'Lit': {
        'service_code': ('service', Service, 'code'),
        'statut_lit_code': ('statut', StatutLit, 'code'),
    },
    'MouvementPatient': {
        'hospitalisation_id': ('hospitalisation', Hospitalisation, 'id'),
        'ancienne_unite_nom': ('ancienne_unite', Unite, 'nom'),
        'nouvelle_unite_nom': ('nouvelle_unite', Unite, 'nom'),
    },
    'Sortie': {
        'patient_numero': ('patient', Patient, 'numero_patient'),
        'hospitalisation_id': ('hospitalisation', Hospitalisation, 'id'),
        'admission_id': ('admission', Admission, 'id'),
        'service_destinataire_code': ('service_destinataire', Service, 'code'),
    },
    'Deces': {
        'patient_numero': ('patient', Patient, 'numero_patient'),
        'episode_atu_id': ('episode_atu', EpisodeATU, 'id'),
        'hospitalisation_id': ('hospitalisation', Hospitalisation, 'id'),
    },
}


COLONNES_IMPORT_EXPORT = {
    'Unite': [
        ('service__code', 'service_code'),
        ('nom', 'nom'),
        ('code', 'code'),
        ('description', 'description'),
    ],
    'EpisodeATU': [
        ('visite__id', 'visite_id'),
        ('patient_anonyme', 'patient_anonyme'),
        ('date_heure_arrivee', 'date_heure_arrivee'),
        ('mode_arrivee', 'mode_arrivee'),
        ('triage', 'triage'),
        ('statut_episode', 'statut_episode'),
        ('duree', 'duree'),
        ('raison', 'raison'),
        ('action', 'action'),
        ('decision', 'decision'),
    ],
    'Admission': [
        ('numero_admission', 'numero_admission'),
        ('patient__numero_patient', 'patient_numero'),
        ('episode_atu__id', 'episode_atu_id'),
        ('date_heure_admission', 'date_heure_admission'),
        ('service__code', 'service_code'),
        ('unite__nom', 'unite_nom'),
        ('motif_admission', 'motif_admission'),
        ('type_admission', 'type_admission'),
        ('statut', 'statut'),
    ],
    'Hospitalisation': [
        ('admission__id', 'admission_id'),
        ('patient__numero_patient', 'patient_numero'),
        ('date_heure_entree', 'date_heure_entree'),
        ('service__code', 'service_code'),
        ('unite__nom', 'unite_nom'),
        ('lit__numero_lit', 'lit_numero'),
        ('motif_hospitalisation', 'motif_hospitalisation'),
        ('diagnostic_admission', 'diagnostic_admission'),
        ('date_heure_sortie', 'date_heure_sortie'),
    ],
    'Lit': [
        ('service__code', 'service_code'),
        ('numero_lit', 'numero_lit'),
        ('statut__code', 'statut_lit_code'),
    ],
    'MouvementPatient': [
        ('hospitalisation__id', 'hospitalisation_id'),
        ('type_mouvement', 'type_mouvement'),
        ('ancienne_unite__nom', 'ancienne_unite_nom'),
        ('nouvelle_unite__nom', 'nouvelle_unite_nom'),
        ('motif', 'motif'),
        ('date_heure', 'date_heure'),
    ],
    'Sortie': [
        ('patient__numero_patient', 'patient_numero'),
        ('hospitalisation__id', 'hospitalisation_id'),
        ('admission__id', 'admission_id'),
        ('type_sortie', 'type_sortie'),
        ('motif', 'motif'),
        ('note', 'note'),
        ('diagnostic', 'diagnostic'),
        ('date_heure', 'date_heure'),
        ('engagement', 'engagement'),
        ('service_destinataire__code', 'service_destinataire_code'),
    ],
    'Deces': [
        ('patient__numero_patient', 'patient_numero'),
        ('episode_atu__id', 'episode_atu_id'),
        ('hospitalisation__id', 'hospitalisation_id'),
        ('date_heure_deces', 'date_heure_deces'),
        ('cause_directe', 'cause_directe'),
        ('cause_initiale', 'cause_initiale'),
        ('cause_associee', 'cause_associee'),
        ('type_cause', 'type_cause'),
        ('manoeuvres_reanimation', 'manoeuvres_reanimation'),
        ('duree_reanimation', 'duree_reanimation'),
        ('autopsie_demandee', 'autopsie_demandee'),
        ('autopsie_realisee', 'autopsie_realisee'),
        ('certificat_etabli', 'certificat_etabli'),
        ('observations', 'observations'),
    ],
}


ORDRE_EXPORT = {
    'Unite': ('service__nom', 'nom'),
    'EpisodeATU': ('-date_heure_arrivee',),
    'Admission': ('patient__numero_patient', '-date_heure_admission'),
    'Hospitalisation': ('patient__numero_patient', '-date_heure_entree'),
    'Lit': ('service__nom', 'numero_lit'),
    'MouvementPatient': ('hospitalisation__id', '-date_heure'),
    'Sortie': ('patient__numero_patient', '-date_heure'),
    'Deces': ('patient__numero_patient', '-date_heure_deces'),
}


_EXEMPLES_VALEURS = {
    'patient_numero': 'PAT-2026-000001',
    'visite_id': '<uuid>',
    'episode_atu_id': '<uuid>',
    'admission_id': '<uuid>',
    'hospitalisation_id': '<uuid>',
    'service_code': 'PED',
    'unite_nom': 'Pédiatrie A',
    'statut_lit_code': 'LIBRE',
    'lit_numero': '101A',
    'service_destinataire_code': 'PED',
    'ancienne_unite_nom': '',
    'nouvelle_unite_nom': 'Pédiatrie B',
    'patient_anonyme': 'false',
    'date_heure_arrivee': '2026-03-15 08:30',
    'date_heure_admission': '2026-03-15 10:00',
    'date_heure_entree': '2026-03-15 11:00',
    'date_heure_sortie': '',
    'date_heure': '2026-03-15 10:00',
    'date_heure_deces': '2026-03-15 22:00',
    'mode_arrivee': 'spontane',
    'triage': 'orange',
    'statut_episode': 'en_cours',
    'duree': '2h',
    'raison': 'Fièvre + déshydratation',
    'action': 'Perfusion SSI 500 mL + paracétamol 15 mg/kg',
    'decision': 'hospitalisation',
    'motif_admission': 'Déshydratation sévère',
    'type_admission': 'atu',
    'statut': 'brouillon',
    'motif_hospitalisation': 'Paludisme grave',
    'diagnostic_admission': 'Paludisme',
    'type_mouvement': 'transfert_lit',
    'motif': '',
    'type_sortie': 'amelioration',
    'note': '',
    'diagnostic': 'Paludisme guéri',
    'engagement': '',
    'cause_directe': 'Arrêt cardio-respiratoire',
    'cause_initiale': 'Paludisme grave',
    'cause_associee': 'Anémie sévère',
    'type_cause': 'naturelle',
    'manoeuvres_reanimation': 'RCP 30 min, intubation, adrénaline x3',
    'duree_reanimation': '30 min',
    'autopsie_demandee': 'false',
    'autopsie_realisee': 'false',
    'certificat_etabli': 'false',
    'observations': '',
    'nom': 'Pédiatrie A',
    'code': 'PEDA',
    'description': '',
    'numero_lit': '101A',
    'numero_admission': '',
}


def exemple_ligne_pour(modele_label: str) -> list[str]:
    return [_EXEMPLES_VALEURS.get(nom, '') for _, nom in COLONNES_IMPORT_EXPORT[modele_label]]


# ╔════════════════════════════════════════════════════════════╗
# ║  IMPORT / EXPORT — formulaires                             ║
# ╚════════════════════════════════════════════════════════════╝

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


class UniteImportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Unite
        fields = ['service', 'nom', 'code', 'description']


class EpisodeATUImportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = EpisodeATU
        fields = [
            'visite', 'patient_anonyme', 'date_heure_arrivee',
            'mode_arrivee', 'triage', 'statut_episode', 'duree',
            'raison', 'action', 'decision',
        ]


class AdmissionImportForm(BootstrapFormMixin, forms.ModelForm):
    numero_admission = forms.CharField(required=False)

    class Meta:
        model = Admission
        fields = [
            'numero_admission', 'patient', 'episode_atu',
            'date_heure_admission', 'service', 'unite',
            'motif_admission', 'type_admission', 'statut',
        ]

    def clean_numero_admission(self):
        val = (self.cleaned_data.get('numero_admission') or '').strip()
        if not val:
            return ''
        if Admission.all_objects.filter(numero_admission=val).exists():
            raise ValidationError("Ce numéro d'admission est déjà utilisé.")
        return val


class HospitalisationImportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Hospitalisation
        fields = [
            'admission', 'patient', 'date_heure_entree',
            'service', 'unite', 'lit',
            'motif_hospitalisation', 'diagnostic_admission',
            'date_heure_sortie',
        ]


class LitImportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Lit
        fields = ['service', 'numero_lit', 'statut']


class SortieImportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Sortie
        fields = [
            'patient', 'hospitalisation', 'admission',
            'type_sortie', 'motif', 'note', 'diagnostic',
            'date_heure', 'engagement', 'service_destinataire',
        ]


class DecesImportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Deces
        fields = [
            'patient', 'episode_atu', 'hospitalisation',
            'date_heure_deces', 'cause_directe', 'cause_initiale',
            'cause_associee', 'type_cause', 'manoeuvres_reanimation',
            'duree_reanimation', 'autopsie_demandee', 'autopsie_realisee',
            'certificat_etabli', 'observations',
        ]
        
        