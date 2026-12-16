"""
Formulaires dynamiques M08.

Les formulaires d'instance sont construits à la volée à partir des
templates (build_*), car les champs dépendent du template matérialisé.

Limite connue : `valeur_choix_multiple` n'est pas géré par
`build_signe_completer_form` (seul `valeur_choix` simple l'est).
"""
from django import forms


# ============================================================
# Signe à compléter — formulaire dynamique
# ============================================================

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


# ============================================================
# Temps — formulaire complet d'un temps
# ============================================================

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


# ============================================================
# Instance complète — liste de tous les temps
# ============================================================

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


