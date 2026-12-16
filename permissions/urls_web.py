from django.urls import path
from . import views_web as v

app_name = 'permissions_web'

urlpatterns = [
    path('', v.accueil, name='accueil'),

    path('droits/', v.DroitAccesListView.as_view(), name='droit_liste'),
    path('droits/nouveau/', v.DroitAccesCreateView.as_view(), name='droit_create'),
    path('droits/importer/', v.droit_import, name='droit_import'),
    path('droits/exporter/', v.droit_export, name='droit_export'),
    path('droits/<uuid:pk>/', v.DroitAccesDetailView.as_view(), name='droit_detail'),
    path('droits/<uuid:pk>/editer/', v.DroitAccesUpdateView.as_view(), name='droit_update'),
    path('droits/<uuid:pk>/supprimer/', v.DroitAccesDeleteView.as_view(), name='droit_delete'),
]
