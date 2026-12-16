from django.urls import path

from . import views_web as v

app_name = 'parcours_web'

urlpatterns = [
    # Accueil
    path('', v.accueil, name='accueil'),

    # API AJAX
    path('api/lits-disponibles/', v.api_lits_disponibles, name='api_lits_disponibles'),

    # Épisode ATU
    path('atu/', v.EpisodeATUListView.as_view(), name='atu_liste'),
    path('atu/nouveau/', v.EpisodeATUCreateView.as_view(), name='atu_create'),
    path('atu/<uuid:pk>/', v.EpisodeATUDetailView.as_view(), name='atu_detail'),
    path('atu/<uuid:pk>/editer/', v.EpisodeATUUpdateView.as_view(), name='atu_update'),
    path('atu/<uuid:pk>/supprimer/', v.EpisodeATUDeleteView.as_view(), name='atu_delete'),
    path('atu/<uuid:pk>/clore/', v.atu_clore, name='atu_clore'),
    path('atu/<uuid:pk>/audio/', v.atu_audio_upload, name='atu_audio_upload'),
    path('atu/importer/', v.atu_import, name='atu_import'),
    path('atu/exporter/', v.atu_export, name='atu_export'),

    # Admission
    path('admissions/', v.AdmissionListView.as_view(), name='admission_liste'),
    path('admissions/nouvelle/', v.AdmissionCreateView.as_view(), name='admission_create'),
    path('atu/<uuid:episode_pk>/admission/nouvelle/',
         v.AdmissionCreateView.as_view(), name='admission_create_from_atu'),
    path('admissions/<uuid:pk>/', v.AdmissionDetailView.as_view(), name='admission_detail'),
    path('admissions/<uuid:pk>/editer/', v.AdmissionUpdateView.as_view(), name='admission_update'),
    path('admissions/<uuid:pk>/supprimer/', v.AdmissionDeleteView.as_view(), name='admission_delete'),
    path('admissions/<uuid:pk>/valider/', v.admission_valider, name='admission_valider'),
    path('admissions/importer/', v.admission_import, name='admission_import'),
    path('admissions/exporter/', v.admission_export, name='admission_export'),

    # Hospitalisation
    path('hospitalisations/', v.HospitalisationListView.as_view(), name='hospitalisation_liste'),
    path('hospitalisations/nouvelle/', v.HospitalisationCreateView.as_view(), name='hospitalisation_create'),
    path('admissions/<uuid:admission_pk>/hospitalisation/nouvelle/',
         v.HospitalisationCreateView.as_view(), name='hospitalisation_create_from_admission'),
    path('hospitalisations/<uuid:pk>/', v.HospitalisationDetailView.as_view(), name='hospitalisation_detail'),
    path('hospitalisations/<uuid:pk>/editer/', v.HospitalisationUpdateView.as_view(), name='hospitalisation_update'),
    path('hospitalisations/<uuid:pk>/supprimer/', v.HospitalisationDeleteView.as_view(), name='hospitalisation_delete'),
    path('hospitalisations/<uuid:pk>/sortir/', v.hospitalisation_sortir, name='hospitalisation_sortir'),
    path('hospitalisations/importer/', v.hospitalisation_import, name='hospitalisation_import'),
    path('hospitalisations/exporter/', v.hospitalisation_export, name='hospitalisation_export'),

    # Sortie
    path('admissions/<uuid:admission_pk>/sortie/nouvelle/',
         v.SortieCreateView.as_view(), name='sortie_create'),
    path('hospitalisations/<uuid:hospitalisation_pk>/sortie/nouvelle/',
         v.SortieCreateView.as_view(), name='sortie_create_from_hosp'),
    path('sorties/<uuid:pk>/', v.SortieDetailView.as_view(), name='sortie_detail'),
    path('sorties/<uuid:pk>/editer/', v.SortieUpdateView.as_view(), name='sortie_update'),

    # Décès
    path('deces/', v.DecesListView.as_view(), name='deces_liste'),
    path('deces/nouveau/', v.DecesCreateView.as_view(), name='deces_create'),
    path('atu/<uuid:episode_pk>/deces/nouveau/',
         v.DecesCreateView.as_view(), name='deces_create_from_atu'),
    path('hospitalisations/<uuid:hospitalisation_pk>/deces/nouveau/',
         v.DecesCreateView.as_view(), name='deces_create_from_hosp'),
    path('deces/<uuid:pk>/', v.DecesDetailView.as_view(), name='deces_detail'),
    path('deces/<uuid:pk>/editer/', v.DecesUpdateView.as_view(), name='deces_update'),
    path('deces/<uuid:pk>/supprimer/', v.DecesDeleteView.as_view(), name='deces_delete'),
    path('deces/importer/', v.deces_import, name='deces_import'),
    path('deces/exporter/', v.deces_export, name='deces_export'),

    # Lit
    path('lits/', v.LitListView.as_view(), name='lit_liste'),
    path('lits/nouveau/', v.LitCreateView.as_view(), name='lit_create'),
    path('lits/<uuid:pk>/editer/', v.LitUpdateView.as_view(), name='lit_update'),
    path('lits/<uuid:pk>/supprimer/', v.LitDeleteView.as_view(), name='lit_delete'),
    path('lits/importer/', v.lit_import, name='lit_import'),
    path('lits/exporter/', v.lit_export, name='lit_export'),

    # Unité
    path('unites/', v.UniteListView.as_view(), name='unite_liste'),
    path('unites/nouvelle/', v.UniteCreateView.as_view(), name='unite_create'),
    path('unites/<uuid:pk>/editer/', v.UniteUpdateView.as_view(), name='unite_update'),
    path('unites/<uuid:pk>/supprimer/', v.UniteDeleteView.as_view(), name='unite_delete'),

    # Mouvement patient
    path('hospitalisations/<uuid:hospitalisation_pk>/mouvement/nouveau/',
         v.MouvementPatientCreateView.as_view(), name='mouvement_create'),
]

