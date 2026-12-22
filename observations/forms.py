"""
Formulaires M08 observations.

Deux familles :
1. ModelForm (BootstrapFormMixin) → CRUD des templates et gabarits
   (structure : ObservationTemplate, EvolutionTemplate, GabaritTemplate
    et leurs enfants Appareil/Temps/Signe).
2. Formulaires dynamiques (build_*) → saisie des instances patient
   (données), construits à la volée depuis les templates matérialisés.

Conventions :
- `cree_par` n'est JAMAIS dans les `fields` (rempli par la vue).
- Les widgets Bootstrap sont ajoutés par BootstrapFormMixin → on ne
  déclare un widget que pour surcharger un attribut (rows, placeholder…).
- `options` (JSONField) est exposé via un CharField « séparé par virgules »
  avec clean_options() → liste Python.
- Aucun ModelForm pour les *Instance : la création d'une instance se fait
  côté vue à partir d'une Admission (M10) ou Hospitalisation (M10) déjà
  existante. M08 ne recrée pas ce qui appartient à M10.
"""
import json

from django import forms
from django.core.exceptions import ValidationError

from core.forms import BootstrapFormMixin

from .models import (
    ObservationTemplate, ObservationAppareilTemplate,
    ObservationTempsTemplate, ObservationSigneCocherTemplate,
    ObservationSigneCompleterTemplate,
    EvolutionTemplate, EvolutionAppareilTemplate,
    EvolutionTempsTemplate, EvolutionSigneCocherTemplate,
    EvolutionSigneCompleterTemplate,
    GabaritTemplate, GabaritAppareil, GabaritTemps,
    GabaritSigneCocher, GabaritSigneCompleter,
)


# ══════════════════════════════════════════════════════════════
#  Champ réutilisable : options JSONField ↔ liste séparée par virgules
# ══════════════════════════════════════════════════════════════

class OptionsListField(forms.CharField):
    """
    Champ texte « A, B, C » ↔ liste Python ['A', 'B', 'C'].
    Utilisé pour `options` (JSONField) des signes à compléter.
    Accepte aussi du JSON collé tel quel : '["A", "B"]'.
    """

    def prepare_value(self, value):
        if isinstance(value, (list, tuple)):
            return ", ".join(str(v) for v in value)
        return value or ""

    def clean(self, value):
        value = super().clean(value)
        if not value:
            return []
        if isinstance(value, list):
            return value
        stripped = value.strip()
        if stripped.startswith("["):
            try:
                parsed = json.loads(stripped)
                if isinstance(parsed, list):
                    return [str(v).strip() for v in parsed if str(v).strip()]
            except json.JSONDecodeError:
                pass
        return [item.strip() for item in stripped.split(",") if item.strip()]


# ══════════════════════════════════════════════════════════════
#  Mixin de validation partagé par les 3 formulaires « signe compléter »
# ══════════════════════════════════════════════════════════════

class _SigneCompleterCleanMixin:
    """Règles de validation communes aux 3 formulaires de signe à compléter."""

    def clean(self):
        cleaned = super().clean()
        type_valeur = cleaned.get('type_valeur')
        options = cleaned.get('options') or []
        vmin = cleaned.get('valeur_min')
        vmax = cleaned.get('valeur_max')

        if type_valeur == 'choix' and not options:
            self.add_error(
                'options',
                "Au moins une option est requise pour un signe de type « Choix unique ».",
            )
        if vmin is not None and vmax is not None and vmin > vmax:
            self.add_error('valeur_min', "La valeur min doit être ≤ valeur max.")
        return cleaned


# ══════════════════════════════════════════════════════════════
#  1. OBSERVATION — TEMPLATES
# ══════════════════════════════════════════════════════════════

class ObservationTemplateForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = ObservationTemplate
        fields = [
            'service', 'nom', 'description',
            'version', 'est_actif', 'est_par_defaut',
        ]

    def clean(self):
        cleaned = super().clean()
        service = cleaned.get('service')
        est_par_defaut = cleaned.get('est_par_defaut')

        if est_par_defaut and service:
            qs = ObservationTemplate.objects.filter(
                service=service, est_par_defaut=True,
            )
            if self.instance and self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                self.add_error(
                    'est_par_defaut',
                    "Un autre template de ce service est déjà marqué « par défaut ».",
                )
        return cleaned


class ObservationAppareilTemplateForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = ObservationAppareilTemplate
        fields = ['template', 'appareil', 'ordre', 'description']


class ObservationTempsTemplateForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = ObservationTempsTemplate
        fields = ['appareil_template', 'nom', 'ordre', 'description']


class ObservationSigneCocherTemplateForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = ObservationSigneCocherTemplate
        fields = ['temps_template', 'nom', 'ordre', 'description']


class ObservationSigneCompleterTemplateForm(
    _SigneCompleterCleanMixin, BootstrapFormMixin, forms.ModelForm,
):
    options = OptionsListField(
        required=False,
        label="Options",
        help_text="Liste séparée par des virgules (ex. : normal, augmenté, diminué).",
    )

    class Meta:
        model = ObservationSigneCompleterTemplate
        fields = [
            'temps_template', 'nom', 'type_valeur', 'options',
            'unite', 'valeur_min', 'valeur_max', 'ordre', 'description',
        ]


# ══════════════════════════════════════════════════════════════
#  2. ÉVOLUTION — TEMPLATES
# ══════════════════════════════════════════════════════════════

class EvolutionTemplateForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = EvolutionTemplate
        fields = [
            'patient', 'hospitalisation', 'nom', 'description',
            'version', 'est_actif', 'est_par_defaut',
        ]

    def clean(self):
        cleaned = super().clean()
        patient = cleaned.get('patient')
        est_par_defaut = cleaned.get('est_par_defaut')

        if est_par_defaut and patient:
            qs = EvolutionTemplate.objects.filter(
                patient=patient, est_par_defaut=True,
            )
            if self.instance and self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                self.add_error(
                    'est_par_defaut',
                    "Un autre template d'évolution de ce patient est déjà marqué « par défaut ».",
                )
        return cleaned


class EvolutionAppareilTemplateForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = EvolutionAppareilTemplate
        fields = ['template', 'appareil', 'ordre', 'description']


class EvolutionTempsTemplateForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = EvolutionTempsTemplate
        fields = ['appareil_template', 'nom', 'ordre', 'description']


class EvolutionSigneCocherTemplateForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = EvolutionSigneCocherTemplate
        fields = ['temps_template', 'nom', 'ordre', 'description']


class EvolutionSigneCompleterTemplateForm(
    _SigneCompleterCleanMixin, BootstrapFormMixin, forms.ModelForm,
):
    options = OptionsListField(
        required=False,
        label="Options",
        help_text="Liste séparée par des virgules (ex. : normal, augmenté, diminué).",
    )

    class Meta:
        model = EvolutionSigneCompleterTemplate
        fields = [
            'temps_template', 'nom', 'type_valeur', 'options',
            'unite', 'valeur_min', 'valeur_max', 'ordre', 'description',
        ]


# ══════════════════════════════════════════════════════════════
#  3. GABARITS
# ══════════════════════════════════════════════════════════════

class GabaritTemplateForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = GabaritTemplate
        fields = ['nom', 'description', 'categorie', 'est_actif']


class GabaritAppareilForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = GabaritAppareil
        fields = ['gabarit', 'appareil', 'ordre', 'description']


class GabaritTempsForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = GabaritTemps
        fields = ['appareil', 'nom', 'ordre', 'description']


class GabaritSigneCocherForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = GabaritSigneCocher
        fields = ['temps', 'nom', 'ordre', 'description']


class GabaritSigneCompleterForm(
    _SigneCompleterCleanMixin, BootstrapFormMixin, forms.ModelForm,
):
    options = OptionsListField(
        required=False,
        label="Options",
        help_text="Liste séparée par des virgules (ex. : normal, augmenté, diminué).",
    )

    class Meta:
        model = GabaritSigneCompleter
        fields = [
            'temps', 'nom', 'type_valeur', 'options',
            'unite', 'valeur_min', 'valeur_max', 'ordre', 'description',
        ]


# ══════════════════════════════════════════════════════════════
#  4. FORMULAIRES DYNAMIQUES — SAISIE DES INSTANCES
# ══════════════════════════════════════════════════════════════
#
# Ces builders remplissent une instance DÉJÀ créée (à partir d'une
# Admission/Hospitalisation M10 existante). Ils ne créent pas l'instance.

def build_signe_completer_form(signe_template, instance=None, data=None, prefix=None):
    """
    Construit un Form à UN champ selon le type_valeur du template.
    `data` transmis → is_valid() fonctionne.
    """
    field_name = {
        "texte": "valeur_texte",
        "nombre": "valeur_nombre",
        "echelle": "valeur_nombre",
        "choix": "valeur_choix",
    }[signe_template.type_valeur]

    if signe_template.type_valeur == "texte":
        field = forms.CharField(
            required=False,
            widget=forms.TextInput(attrs={"class": "form-control"}),
        )
    elif signe_template.type_valeur == "nombre":
        field = forms.FloatField(
            required=False,
            widget=forms.NumberInput(attrs={"class": "form-control", "step": "any"}),
        )
    elif signe_template.type_valeur == "echelle":
        field = forms.FloatField(
            required=False,
            widget=forms.NumberInput(attrs={
                "class": "form-control",
                "step": "any",
                "min": signe_template.valeur_min if signe_template.valeur_min is not None else 0,
                "max": signe_template.valeur_max if signe_template.valeur_max is not None else 10,
            }),
        )
    elif signe_template.type_valeur == "choix":
        options = [(o, o) for o in (signe_template.options or [])]
        field = forms.ChoiceField(
            required=False,
            choices=[("", "—")] + options,
            widget=forms.Select(attrs={"class": "form-select"}),
        )
    else:
        field = forms.CharField(required=False)

    FormClass = type(f"SF_{signe_template.id}", (forms.Form,), {field_name: field})
    initial = {}
    if instance and instance.pk:
        val = getattr(instance, field_name, None)
        if val not in (None, ""):
            initial[field_name] = val
    return FormClass(data=data, initial=initial, prefix=prefix)


def build_temps_form(temps_instance, data=None):
    """Retourne un dict avec le temps + ses formulaires (observations, cocher, completer)."""
    obs_form = forms.Form(
        data=data,
        prefix=f"temps_{temps_instance.id}",
        auto_id=f"id_temps_{temps_instance.id}",
    )
    obs_form.fields["observations"] = forms.CharField(
        required=False,
        initial=temps_instance.observations,
        widget=forms.Textarea(attrs={"class": "form-control", "rows": 2}),
    )

    cocher_forms = []
    for sc in temps_instance.signes_cocher.select_related("signe_template").all():
        f = forms.Form(
            data=data,
            prefix=f"cocher_{sc.id}",
            auto_id=f"id_cocher_{sc.id}",
        )
        f.fields["present"] = forms.ChoiceField(
            required=False,
            initial=sc.present,
            choices=[
                ("non_evalue", "Non évalué"),
                ("present", "Présent"),
                ("absent", "Absent"),
            ],
            widget=forms.Select(attrs={"class": "form-select"}),
        )
        cocher_forms.append((sc, f))

    completer_forms = []
    for scom in temps_instance.signes_completer.select_related("signe_template").all():
        f = build_signe_completer_form(
            scom.signe_template, instance=scom, data=data,
            prefix=f"completer_{scom.id}",
        )
        completer_forms.append((scom, f))

    return {
        "temps": temps_instance,
        "observations_form": obs_form,
        "cocher_forms": cocher_forms,
        "completer_forms": completer_forms,
    }


def build_instance_forms(instance, temps_model, data=None):
    """
    Construit la liste des formulaires pour tous les temps d'une instance.
    Renvoie une LISTE de dicts (un par temps), jamais les modèles bruts.
    """
    temps_qs = (
        temps_model.objects
        .filter(appareil_instance__instance=instance)
        .select_related(
            "temps_template",
            "appareil_instance",
            "appareil_instance__appareil_template",
        )
        .order_by("appareil_instance__ordre", "ordre")
    )
    return [build_temps_form(t, data=data) for t in temps_qs]


