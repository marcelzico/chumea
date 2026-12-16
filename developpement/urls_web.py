from django.urls import path

from . import views_web as v

app_name = 'developpement_web'

urlpatterns = [
    path('', v.accueil, name='accueil'),

    # DPM
    path('dpm/', v.DPMListView.as_view(), name='dpm_liste'),
    path('dpm/nouveau/', v.DPMCreateView.as_view(), name='dpm_create'),
    path('dpm/importer/', v.dpm_import, name='dpm_import'),
    path('dpm/exporter/', v.dpm_export, name='dpm_export'),
    path('dpm/<uuid:pk>/', v.DPMDetailView.as_view(), name='dpm_detail'),
    path('dpm/<uuid:pk>/editer/', v.DPMUpdateView.as_view(), name='dpm_update'),
    path('dpm/<uuid:pk>/supprimer/', v.DPMDeleteView.as_view(), name='dpm_delete'),

    # Staturo-pondéral
    path('staturo/', v.StaturoListView.as_view(), name='staturo_liste'),
    path('staturo/nouveau/', v.StaturoCreateView.as_view(), name='staturo_create'),
    path('staturo/importer/', v.staturo_import, name='staturo_import'),
    path('staturo/exporter/', v.staturo_export, name='staturo_export'),
    path('staturo/<uuid:pk>/', v.StaturoDetailView.as_view(), name='staturo_detail'),
    path('staturo/<uuid:pk>/editer/', v.StaturoUpdateView.as_view(), name='staturo_update'),
    path('staturo/<uuid:pk>/supprimer/', v.StaturoDeleteView.as_view(), name='staturo_delete'),

    # Tanner garçon
    path('tanner-garcon/', v.TannerGarconListView.as_view(), name='tanner_garcon_liste'),
    path('tanner-garcon/nouveau/', v.TannerGarconCreateView.as_view(), name='tanner_garcon_create'),
    path('tanner-garcon/importer/', v.tanner_garcon_import, name='tanner_garcon_import'),
    path('tanner-garcon/exporter/', v.tanner_garcon_export, name='tanner_garcon_export'),
    path('tanner-garcon/<uuid:pk>/', v.TannerGarconDetailView.as_view(), name='tanner_garcon_detail'),
    path('tanner-garcon/<uuid:pk>/editer/', v.TannerGarconUpdateView.as_view(), name='tanner_garcon_update'),
    path('tanner-garcon/<uuid:pk>/supprimer/', v.TannerGarconDeleteView.as_view(), name='tanner_garcon_delete'),

    # Tanner fille
    path('tanner-fille/', v.TannerFilleListView.as_view(), name='tanner_fille_liste'),
    path('tanner-fille/nouveau/', v.TannerFilleCreateView.as_view(), name='tanner_fille_create'),
    path('tanner-fille/importer/', v.tanner_fille_import, name='tanner_fille_import'),
    path('tanner-fille/exporter/', v.tanner_fille_export, name='tanner_fille_export'),
    path('tanner-fille/<uuid:pk>/', v.TannerFilleDetailView.as_view(), name='tanner_fille_detail'),
    path('tanner-fille/<uuid:pk>/editer/', v.TannerFilleUpdateView.as_view(), name='tanner_fille_update'),
    path('tanner-fille/<uuid:pk>/supprimer/', v.TannerFilleDeleteView.as_view(), name='tanner_fille_delete'),

    # Synthèse par patient
    path('patients/<uuid:pk>/', v.PatientDeveloppementDetailView.as_view(), name='patient_detail'),
]

