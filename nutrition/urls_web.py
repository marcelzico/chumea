from django.urls import path
from . import views_web as v

app_name = 'nutrition_web'

urlpatterns = [
    # Accueil
    path('', v.accueil, name='accueil'),

    # API interne
    path('api/patients/', v.api_patients, name='api_patients'),

    # Allaitement
    path('allaitements/', v.AllaitementListView.as_view(), name='allaitement_liste'),
    path('allaitements/nouveau/', v.AllaitementCreateView.as_view(), name='allaitement_create'),
    path('allaitements/<uuid:pk>/', v.AllaitementDetailView.as_view(), name='allaitement_detail'),
    path('allaitements/<uuid:pk>/modifier/', v.AllaitementUpdateView.as_view(), name='allaitement_update'),
    path('allaitements/<uuid:pk>/supprimer/', v.AllaitementDeleteView.as_view(), name='allaitement_delete'),
    path('allaitements/importer/', v.allaitement_import, name='allaitement_import'),
    path('allaitements/exporter/', v.allaitement_export, name='allaitement_export'),

    # Alimentation
    path('alimentations/', v.AlimentationListView.as_view(), name='alimentation_liste'),
    path('alimentations/nouveau/', v.AlimentationCreateView.as_view(), name='alimentation_create'),
    path('alimentations/<uuid:pk>/', v.AlimentationDetailView.as_view(), name='alimentation_detail'),
    path('alimentations/<uuid:pk>/modifier/', v.AlimentationUpdateView.as_view(), name='alimentation_update'),
    path('alimentations/<uuid:pk>/supprimer/', v.AlimentationDeleteView.as_view(), name='alimentation_delete'),
    path('alimentations/importer/', v.alimentation_import, name='alimentation_import'),
    path('alimentations/exporter/', v.alimentation_export, name='alimentation_export'),

    # VaccinationPev
    path('vaccinations-pev/', v.VaccinationPevListView.as_view(), name='vaccination_pev_liste'),
    path('vaccinations-pev/nouveau/', v.VaccinationPevCreateView.as_view(), name='vaccination_pev_create'),
    path('vaccinations-pev/<uuid:pk>/', v.VaccinationPevDetailView.as_view(), name='vaccination_pev_detail'),
    path('vaccinations-pev/<uuid:pk>/modifier/', v.VaccinationPevUpdateView.as_view(), name='vaccination_pev_update'),
    path('vaccinations-pev/<uuid:pk>/supprimer/', v.VaccinationPevDeleteView.as_view(), name='vaccination_pev_delete'),
    path('vaccinations-pev/importer/', v.vaccination_pev_import, name='vaccination_pev_import'),
    path('vaccinations-pev/exporter/', v.vaccination_pev_export, name='vaccination_pev_export'),

    # VaccinationHorsPev
    path('vaccinations-hors-pev/', v.VaccinationHorsPevListView.as_view(), name='vaccination_hors_pev_liste'),
    path('vaccinations-hors-pev/nouveau/', v.VaccinationHorsPevCreateView.as_view(), name='vaccination_hors_pev_create'),
    path('vaccinations-hors-pev/<uuid:pk>/', v.VaccinationHorsPevDetailView.as_view(), name='vaccination_hors_pev_detail'),
    path('vaccinations-hors-pev/<uuid:pk>/modifier/', v.VaccinationHorsPevUpdateView.as_view(), name='vaccination_hors_pev_update'),
    path('vaccinations-hors-pev/<uuid:pk>/supprimer/', v.VaccinationHorsPevDeleteView.as_view(), name='vaccination_hors_pev_delete'),
    path('vaccinations-hors-pev/importer/', v.vaccination_hors_pev_import, name='vaccination_hors_pev_import'),
    path('vaccinations-hors-pev/exporter/', v.vaccination_hors_pev_export, name='vaccination_hors_pev_export'),
]

