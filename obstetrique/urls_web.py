from django.urls import path

from . import views_web as v

app_name = 'obstetrique_web'

urlpatterns = [
    path('', v.accueil, name='accueil'),

    # Grossesses
    path('grossesses/', v.GrossesseListView.as_view(), name='grossesse_liste'),
    path('grossesses/nouvelle/', v.GrossesseCreateView.as_view(), name='grossesse_create'),
    path('grossesses/importer/', v.grossesse_import, name='grossesse_import'),
    path('grossesses/exporter/', v.grossesse_export, name='grossesse_export'),
    path('grossesses/<uuid:pk>/', v.GrossesseDetailView.as_view(), name='grossesse_detail'),
    path('grossesses/<uuid:pk>/editer/', v.GrossesseUpdateView.as_view(), name='grossesse_update'),
    path('grossesses/<uuid:pk>/supprimer/', v.GrossesseDeleteView.as_view(), name='grossesse_delete'),

    # Accouchements
    path('accouchements/', v.AccouchementListView.as_view(), name='accouchement_liste'),
    path('accouchements/nouveau/', v.AccouchementCreateView.as_view(), name='accouchement_create'),
    path('accouchements/importer/', v.accouchement_import, name='accouchement_import'),
    path('accouchements/exporter/', v.accouchement_export, name='accouchement_export'),
    path('accouchements/<uuid:pk>/', v.AccouchementDetailView.as_view(), name='accouchement_detail'),
    path('accouchements/<uuid:pk>/editer/', v.AccouchementUpdateView.as_view(), name='accouchement_update'),
    path('accouchements/<uuid:pk>/supprimer/', v.AccouchementDeleteView.as_view(), name='accouchement_delete'),

    # Synthèse par patient
    path('patients/<uuid:pk>/', v.PatientObstetriqueDetailView.as_view(), name='patient_detail'),
]

