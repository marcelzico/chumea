"""
Import / Export bulk de templates (JSON et CSV).

Corrections socle :
- Résolution FK par code (Service.code, Patient.numero_patient) — plus fiable.
- est_actif exporté (round-trip complet).
- Ferme les fichiers ouverts et valide les formats d'entrée.
"""
import csv
import json
from io import TextIOWrapper

from django.db import transaction

from patients.models import Patient
from referentiels.models import Service

from .models import (
    EvolutionAppareilTemplate,
    EvolutionSigneCocherTemplate,
    EvolutionSigneCompleterTemplate,
    EvolutionTemplate,
    EvolutionTempsTemplate,
    ObservationAppareilTemplate,
    ObservationSigneCocherTemplate,
    ObservationSigneCompleterTemplate,
    ObservationTemplate,
    ObservationTempsTemplate,
)


# ============================================================
# Mapping type → classes
# ============================================================

MODELS = {
    "observation": {
        "template": ObservationTemplate,
        "appareil": ObservationAppareilTemplate,
        "temps": ObservationTempsTemplate,
        "signe_cocher": ObservationSigneCocherTemplate,
        "signe_completer": ObservationSigneCompleterTemplate,
    },
    "evolution": {
        "template": EvolutionTemplate,
        "appareil": EvolutionAppareilTemplate,
        "temps": EvolutionTempsTemplate,
        "signe_cocher": EvolutionSigneCocherTemplate,
        "signe_completer": EvolutionSigneCompleterTemplate,
    },
}


# ============================================================
# EXPORT JSON
# ============================================================

def export_template_json(template, type_):
    """Sérialise un template (observation ou evolution) en dict JSON-compatible."""
    data = {
        "type": type_,
        "nom": template.nom,
        "description": template.description,
        "version": template.version,
        "est_actif": template.est_actif,          # C-10
        "est_par_defaut": template.est_par_defaut,
        "appareils": [],
    }
    if type_ == "observation":
        data["service_code"] = template.service.code        # C-9
        data["hopital_code"] = template.service.hopital.code
    else:
        data["patient_numero"] = template.patient.numero_patient  # C-9
        if template.hospitalisation:
            data["hospitalisation_ref"] = str(template.hospitalisation.pk)

    for app in template.appareils.all().order_by("ordre"):
        app_data = {
            "appareil": app.appareil,
            "ordre": app.ordre,
            "description": app.description,
            "temps": [],
        }
        for temps in app.temps.all().order_by("ordre"):
            temps_data = {
                "nom": temps.nom,
                "ordre": temps.ordre,
                "description": temps.description,
                "signes_cocher": [
                    {"nom": sc.nom, "ordre": sc.ordre, "description": sc.description}
                    for sc in temps.signes_cocher.all().order_by("ordre")
                ],
                "signes_completer": [
                    {
                        "nom": scom.nom,
                        "type_valeur": scom.type_valeur,
                        "options": scom.options,
                        "unite": scom.unite,
                        "valeur_min": scom.valeur_min,
                        "valeur_max": scom.valeur_max,
                        "ordre": scom.ordre,
                        "description": scom.description,
                    }
                    for scom in temps.signes_completer.all().order_by("ordre")
                ],
            }
            app_data["temps"].append(temps_data)
        data["appareils"].append(app_data)

    return data


# ============================================================
# IMPORT JSON
# ============================================================

@transaction.atomic
def import_template_json(data, *, service=None, patient=None):
    """
    Crée un template complet depuis un dict JSON.
    - type = "observation" → service (ou data["service_code"])
    - type = "evolution"   → patient (ou data["patient_numero"])
    """
    type_ = data["type"]
    if type_ not in MODELS:
        raise ValueError(f"Type inconnu : {type_}")

    m = MODELS[type_]
    extra = {}

    if type_ == "observation":
        if service is None:
            service_code = data.get("service_code")
            if not service_code:
                raise ValueError("service_code manquant pour un template observation")
            service = Service.objects.get(code=service_code)
        extra["service"] = service
    else:  # evolution
        if patient is None:
            patient_numero = data.get("patient_numero")
            if not patient_numero:
                raise ValueError("patient_numero manquant pour un template evolution")
            patient = Patient.objects.get(numero_patient=patient_numero)
        extra["patient"] = patient

    template = m["template"].objects.create(
        nom=data["nom"],
        description=data.get("description", ""),
        version=data.get("version", 1),
        est_par_defaut=data.get("est_par_defaut", False),
        est_actif=data.get("est_actif", True),
        **extra,
    )

    for app_data in data.get("appareils", []):
        app = m["appareil"].objects.create(
            template=template,
            appareil=app_data["appareil"],
            ordre=app_data.get("ordre", 0),
            description=app_data.get("description", ""),
        )
        for temps_data in app_data.get("temps", []):
            temps = m["temps"].objects.create(
                appareil_template=app,
                nom=temps_data["nom"],
                ordre=temps_data.get("ordre", 0),
                description=temps_data.get("description", ""),
            )
            for sc_data in temps_data.get("signes_cocher", []):
                m["signe_cocher"].objects.create(
                    temps_template=temps,
                    nom=sc_data["nom"],
                    ordre=sc_data.get("ordre", 0),
                    description=sc_data.get("description", ""),
                )
            for scom_data in temps_data.get("signes_completer", []):
                m["signe_completer"].objects.create(
                    temps_template=temps,
                    nom=scom_data["nom"],
                    type_valeur=scom_data.get("type_valeur", "texte"),
                    options=scom_data.get("options", []),
                    unite=scom_data.get("unite", ""),
                    valeur_min=scom_data.get("valeur_min"),
                    valeur_max=scom_data.get("valeur_max"),
                    ordre=scom_data.get("ordre", 0),
                    description=scom_data.get("description", ""),
                )
    return template


# ============================================================
# EXPORT CSV
# ============================================================

CSV_HEADERS = [
    "type", "template_nom", "template_description",
    "appareil", "appareil_ordre",
    "temps", "temps_ordre",
    "signe_type", "signe_nom", "signe_ordre",
    "type_valeur", "options", "unite", "valeur_min", "valeur_max",
]


def export_template_csv(template, type_, writer):
    """Écrit un template en CSV plat (1 ligne par signe)."""
    writer.writerow(CSV_HEADERS)
    for app in template.appareils.all().order_by("ordre"):
        for temps in app.temps.all().order_by("ordre"):
            rows = []
            for sc in temps.signes_cocher.all().order_by("ordre"):
                rows.append({
                    "signe_type": "cocher",
                    "signe_nom": sc.nom,
                    "signe_ordre": sc.ordre,
                    "type_valeur": "", "options": "", "unite": "",
                    "valeur_min": "", "valeur_max": "",
                })
            for scom in temps.signes_completer.all().order_by("ordre"):
                rows.append({
                    "signe_type": "completer",
                    "signe_nom": scom.nom,
                    "signe_ordre": scom.ordre,
                    "type_valeur": scom.type_valeur,
                    "options": json.dumps(scom.options) if scom.options else "",
                    "unite": scom.unite,
                    "valeur_min": scom.valeur_min if scom.valeur_min is not None else "",
                    "valeur_max": scom.valeur_max if scom.valeur_max is not None else "",
                })
            if not rows:
                rows.append({"signe_type": "", "signe_nom": "", "signe_ordre": ""})
            for r in rows:
                writer.writerow([
                    type_,
                    template.nom,
                    template.description,
                    app.appareil,
                    app.ordre,
                    temps.nom,
                    temps.ordre,
                    r["signe_type"],
                    r["signe_nom"],
                    r["signe_ordre"],
                    r.get("type_valeur", ""),
                    r.get("options", ""),
                    r.get("unite", ""),
                    r.get("valeur_min", ""),
                    r.get("valeur_max", ""),
                ])


# ============================================================
# IMPORT CSV
# ============================================================

@transaction.atomic
def import_template_csv(file_obj, *, service=None, patient=None):
    """Importe un CSV plat. Regroupe les lignes par template/appareil/temps."""
    reader = csv.DictReader(TextIOWrapper(file_obj, encoding="utf-8"))

    templates = {}
    for row in reader:
        key = (row["type"], row["template_nom"])
        if key not in templates:
            templates[key] = {
                "type": row["type"],
                "nom": row["template_nom"],
                "description": row["template_description"],
                "appareils": {},
            }
        tpl = templates[key]
        app_key = (row["appareil"], int(row["appareil_ordre"]))
        if app_key not in tpl["appareils"]:
            tpl["appareils"][app_key] = {
                "appareil": row["appareil"],
                "ordre": int(row["appareil_ordre"]),
                "temps": {},
            }
        app = tpl["appareils"][app_key]
        temps_key = (row["temps"], int(row["temps_ordre"]))
        if temps_key not in app["temps"]:
            app["temps"][temps_key] = {
                "nom": row["temps"],
                "ordre": int(row["temps_ordre"]),
                "signes_cocher": [],
                "signes_completer": [],
            }
        temps = app["temps"][temps_key]

        if row["signe_type"] == "cocher" and row["signe_nom"]:
            temps["signes_cocher"].append({
                "nom": row["signe_nom"],
                "ordre": int(row["signe_ordre"] or 0),
            })
        elif row["signe_type"] == "completer" and row["signe_nom"]:
            temps["signes_completer"].append({
                "nom": row["signe_nom"],
                "type_valeur": row["type_valeur"] or "texte",
                "options": json.loads(row["options"]) if row["options"] else [],
                "unite": row["unite"],
                "valeur_min": float(row["valeur_min"]) if row["valeur_min"] else None,
                "valeur_max": float(row["valeur_max"]) if row["valeur_max"] else None,
                "ordre": int(row["signe_ordre"] or 0),
            })

    created = []
    for tpl in templates.values():
        data = {
            "type": tpl["type"],
            "nom": tpl["nom"],
            "description": tpl["description"],
            "appareils": [
                {
                    "appareil": app["appareil"],
                    "ordre": app["ordre"],
                    "temps": list(app["temps"].values()),
                }
                for app in tpl["appareils"].values()
            ],
        }
        created.append(import_template_json(data, service=service, patient=patient))
    return created


# ============================================================
# GABARITS — export/import JSON
# ============================================================

def export_gabarit_json(gabarit):
    from .models import GabaritTemplate  # noqa: F401 (import local intentionnel)
    data = {
        "type": "gabarit",
        "nom": gabarit.nom,
        "description": gabarit.description,
        "categorie": gabarit.categorie,
        "appareils": [],
    }
    for app in gabarit.appareils.all().order_by("ordre"):
        app_data = {
            "appareil": app.appareil,
            "ordre": app.ordre,
            "description": app.description,
            "temps": [],
        }
        for temps in app.temps.all().order_by("ordre"):
            temps_data = {
                "nom": temps.nom,
                "ordre": temps.ordre,
                "description": temps.description,
                "signes_cocher": [
                    {"nom": sc.nom, "ordre": sc.ordre, "description": sc.description}
                    for sc in temps.signes_cocher.all().order_by("ordre")
                ],
                "signes_completer": [
                    {
                        "nom": scom.nom, "type_valeur": scom.type_valeur,
                        "options": scom.options, "unite": scom.unite,
                        "valeur_min": scom.valeur_min, "valeur_max": scom.valeur_max,
                        "ordre": scom.ordre, "description": scom.description,
                    }
                    for scom in temps.signes_completer.all().order_by("ordre")
                ],
            }
            app_data["temps"].append(temps_data)
        data["appareils"].append(app_data)
    return data


@transaction.atomic
def import_gabarit_json(data):
    """Crée un GabaritTemplate complet depuis un dict."""
    from .models import (
        GabaritAppareil,
        GabaritSigneCocher,
        GabaritSigneCompleter,
        GabaritTemplate,
        GabaritTemps,
    )
    gabarit = GabaritTemplate.objects.create(
        nom=data["nom"],
        description=data.get("description", ""),
        categorie=data.get("categorie", "general"),
    )
    for app_data in data.get("appareils", []):
        app = GabaritAppareil.objects.create(
            gabarit=gabarit,
            appareil=app_data["appareil"],
            ordre=app_data.get("ordre", 0),
            description=app_data.get("description", ""),
        )
        for temps_data in app_data.get("temps", []):
            temps = GabaritTemps.objects.create(
                appareil=app,
                nom=temps_data["nom"],
                ordre=temps_data.get("ordre", 0),
                description=temps_data.get("description", ""),
            )
            for sc in temps_data.get("signes_cocher", []):
                GabaritSigneCocher.objects.create(
                    temps=temps, nom=sc["nom"],
                    ordre=sc.get("ordre", 0),
                    description=sc.get("description", ""),
                )
            for scom in temps_data.get("signes_completer", []):
                GabaritSigneCompleter.objects.create(
                    temps=temps, nom=scom["nom"],
                    type_valeur=scom.get("type_valeur", "texte"),
                    options=scom.get("options", []),
                    unite=scom.get("unite", ""),
                    valeur_min=scom.get("valeur_min"),
                    valeur_max=scom.get("valeur_max"),
                    ordre=scom.get("ordre", 0),
                    description=scom.get("description", ""),
                )
    return gabarit


