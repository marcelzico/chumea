"""
URLs M10 — parcours (contexte patient).
Toutes les URLs sont scopées patient : /patients/<patient_pk>/parcours/...
"""
from django.urls import path

from . import views_patient as v

app_name = 'parcours_patient_web'

urlpatterns = [
    # Page principale
    path('<uuid:patient_pk>/parcours/', v.patient_parcours, name='patient_parcours'),

    # Épisode ATU
    path('<uuid:patient_pk>/parcours/atu/nouveau/', v.EpisodeATUCreateViewPatient.as_view(), name='atu_create'),
    path('<uuid:patient_pk>/parcours/atu/<uuid:pk>/', v.EpisodeATUDetailViewPatient.as_view(), name='atu_detail'),
    path('<uuid:patient_pk>/parcours/atu/<uuid:pk>/editer/', v.EpisodeATUUpdateViewPatient.as_view(), name='atu_update'),
    path('<uuid:patient_pk>/parcours/atu/<uuid:pk>/clore/', v.atu_clore, name='atu_clore'),
    path('<uuid:patient_pk>/parcours/atu/<uuid:pk>/audio/', v.atu_audio_upload, name='atu_audio_upload'),

    # Admission
    path('<uuid:patient_pk>/parcours/admission/nouvelle/', v.AdmissionCreateViewPatient.as_view(), name='admission_create'),
    path('<uuid:patient_pk>/parcours/atu/<uuid:episode_pk>/admission/nouvelle/', v.AdmissionCreateViewPatient.as_view(), name='admission_create_from_atu'),
    path('<uuid:patient_pk>/parcours/admission/<uuid:pk>/', v.AdmissionDetailViewPatient.as_view(), name='admission_detail'),
    path('<uuid:patient_pk>/parcours/admission/<uuid:pk>/editer/', v.AdmissionUpdateViewPatient.as_view(), name='admission_update'),
    path('<uuid:patient_pk>/parcours/admission/<uuid:pk>/valider/', v.admission_valider, name='admission_valider'),

    # Hospitalisation
    path('<uuid:patient_pk>/parcours/hospitalisation/nouvelle/', v.HospitalisationCreateViewPatient.as_view(), name='hospitalisation_create'),
    path('<uuid:patient_pk>/parcours/admission/<uuid:admission_pk>/hospitalisation/nouvelle/', v.HospitalisationCreateViewPatient.as_view(), name='hospitalisation_create_from_admission'),
    path('<uuid:patient_pk>/parcours/hospitalisation/<uuid:pk>/', v.HospitalisationDetailViewPatient.as_view(), name='hospitalisation_detail'),
    path('<uuid:patient_pk>/parcours/hospitalisation/<uuid:pk>/editer/', v.HospitalisationUpdateViewPatient.as_view(), name='hospitalisation_update'),
    path('<uuid:patient_pk>/parcours/hospitalisation/<uuid:pk>/sortir/', v.hospitalisation_sortir, name='hospitalisation_sortir'),

    # Sortie
    path('<uuid:patient_pk>/parcours/sortie/nouvelle/', v.SortieCreateViewPatient.as_view(), name='sortie_create'),
    path('<uuid:patient_pk>/parcours/admission/<uuid:admission_pk>/sortie/nouvelle/', v.SortieCreateViewPatient.as_view(), name='sortie_create_from_admission'),
    path('<uuid:patient_pk>/parcours/hospitalisation/<uuid:hospitalisation_pk>/sortie/nouvelle/', v.SortieCreateViewPatient.as_view(), name='sortie_create_from_hosp'),
    path('<uuid:patient_pk>/parcours/sortie/<uuid:pk>/', v.SortieDetailViewPatient.as_view(), name='sortie_detail'),

    # Décès
    path('<uuid:patient_pk>/parcours/deces/nouveau/', v.DecesCreateViewPatient.as_view(), name='deces_create'),
    path('<uuid:patient_pk>/parcours/atu/<uuid:episode_pk>/deces/nouveau/', v.DecesCreateViewPatient.as_view(), name='deces_create_from_atu'),
    path('<uuid:patient_pk>/parcours/hospitalisation/<uuid:hospitalisation_pk>/deces/nouveau/', v.DecesCreateViewPatient.as_view(), name='deces_create_from_hosp'),
    path('<uuid:patient_pk>/parcours/deces/<uuid:pk>/', v.DecesDetailViewPatient.as_view(), name='deces_detail'),
]

