from django.urls import path
from . import views_web as v

app_name = 'consultations_web'

urlpatterns = [
    path('', v.accueil, name='accueil'),

    # Visites
    path('visites/', v.VisiteListView.as_view(), name='visite_liste'),
    path('visites/nouveau/', v.VisiteCreateView.as_view(), name='visite_create'),
    path('visites/importer/', v.visite_import, name='visite_import'),
    path('visites/exporter/', v.visite_export, name='visite_export'),
    path('visites/<uuid:pk>/', v.VisiteDetailView.as_view(), name='visite_detail'),
    path('visites/<uuid:pk>/editer/', v.VisiteUpdateView.as_view(), name='visite_update'),
    path('visites/<uuid:pk>/supprimer/', v.VisiteDeleteView.as_view(), name='visite_delete'),

    # Suivis post-hospitalisation
    path('suivis/', v.SuiviListView.as_view(), name='suivi_liste'),
    path('suivis/nouveau/', v.SuiviCreateView.as_view(), name='suivi_create'),
    path('suivis/importer/', v.suivi_import, name='suivi_import'),
    path('suivis/exporter/', v.suivi_export, name='suivi_export'),
    path('suivis/<uuid:pk>/', v.SuiviDetailView.as_view(), name='suivi_detail'),
    path('suivis/<uuid:pk>/editer/', v.SuiviUpdateView.as_view(), name='suivi_update'),
    path('suivis/<uuid:pk>/supprimer/', v.SuiviDeleteView.as_view(), name='suivi_delete'),
]
