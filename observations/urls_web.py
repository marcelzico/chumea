from django.urls import path

from . import views_web as v
from . import views_bulk as vb

app_name = "observations_web"


urlpatterns = [
    # Accueil / point d'entrée 
    path(
        "patients/<uuid:patient_pk>/",
        v.patient_observations, name="patient_observations",
    ),

    # Admission → observation
    path(
        "patients/<uuid:patient_pk>/admission/",
        v.admission_create, name="admission_create",
    ),
    path(
        "observations/<uuid:pk>/saisie/",
        v.observation_saisie, name="observation_saisie",
    ),
    path(
        "observations/<uuid:pk>/",
        v.observation_detail, name="observation_detail",
    ),

    # Évolution
    path(
        "evolutions/template/<uuid:pk>/editer/",
        v.evolution_template_edit, name="evolution_template_edit",
    ),
    path(
        "evolutions/hospitalisation/<uuid:hospitalisation_pk>/nouvelle/",
        v.evolution_instance_create, name="evolution_instance_create",
    ),
    path(
        "evolutions/<uuid:pk>/saisie/",
        v.evolution_saisie, name="evolution_saisie",
    ),
    path(
        "evolutions/<uuid:pk>/",
        v.evolution_detail, name="evolution_detail",
    ),

    # Gabarits
    path(
        "gabarits/observation/service/<uuid:service_pk>/",
        v.choisir_gabarit_observation, name="choisir_gabarit_observation",
    ),
    path(
        "gabarits/evolution/hospitalisation/<uuid:hospitalisation_pk>/",
        v.choisir_gabarit_evolution, name="choisir_gabarit_evolution",
    ),
]


urlpatterns += [
    # Import / export
    path("templates/importer/", vb.import_template_view, name="import_template"),
    path("templates/creer-json/", vb.create_template_json_inline, name="create_template_json"),

    # Exports
    path("templates/observation/<uuid:pk>/export.json",
         vb.export_observation_template_json, name="export_observation_json"),
    path("templates/observation/<uuid:pk>/export.csv",
         vb.export_observation_template_csv, name="export_observation_csv"),
    path("templates/evolution/<uuid:pk>/export.json",
         vb.export_evolution_template_json, name="export_evolution_json"),
    path("templates/evolution/<uuid:pk>/export.csv",
         vb.export_evolution_template_csv, name="export_evolution_csv"),
    path("templates/gabarit/<uuid:pk>/export.json",
         vb.export_gabarit_json_view, name="export_gabarit_json"),
]