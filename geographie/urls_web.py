from django.urls import path
from . import views_web as v

app_name = 'geographie_web'

urlpatterns = [
    path('', v.accueil, name='accueil'),

    # API cascading
    path('api/regions/', v.api_regions, name='api_regions'),
    path('api/districts/', v.api_districts, name='api_districts'),
    path('api/communes/', v.api_communes, name='api_communes'),
    path('api/fokontany/', v.api_fokontany, name='api_fokontany'),

    # Provinces
    path('provinces/', v.ProvinceListView.as_view(), name='province_liste'),
    path('provinces/nouveau/', v.ProvinceCreateView.as_view(), name='province_create'),
    path('provinces/importer/', v.province_import, name='province_import'),
    path('provinces/exporter/', v.province_export, name='province_export'),
    path('provinces/<uuid:pk>/', v.ProvinceDetailView.as_view(), name='province_detail'),
    path('provinces/<uuid:pk>/editer/', v.ProvinceUpdateView.as_view(), name='province_update'),
    path('provinces/<uuid:pk>/supprimer/', v.ProvinceDeleteView.as_view(), name='province_delete'),

    # Régions
    path('regions/', v.RegionListView.as_view(), name='region_liste'),
    path('regions/nouveau/', v.RegionCreateView.as_view(), name='region_create'),
    path('regions/importer/', v.region_import, name='region_import'),
    path('regions/exporter/', v.region_export, name='region_export'),
    path('regions/<uuid:pk>/', v.RegionDetailView.as_view(), name='region_detail'),
    path('regions/<uuid:pk>/editer/', v.RegionUpdateView.as_view(), name='region_update'),
    path('regions/<uuid:pk>/supprimer/', v.RegionDeleteView.as_view(), name='region_delete'),

    # Districts
    path('districts/', v.DistrictListView.as_view(), name='district_liste'),
    path('districts/nouveau/', v.DistrictCreateView.as_view(), name='district_create'),
    path('districts/importer/', v.district_import, name='district_import'),
    path('districts/exporter/', v.district_export, name='district_export'),
    path('districts/<uuid:pk>/editer/', v.DistrictUpdateView.as_view(), name='district_update'),
    path('districts/<uuid:pk>/supprimer/', v.DistrictDeleteView.as_view(), name='district_delete'),

    # Communes
    path('communes/', v.CommuneListView.as_view(), name='commune_liste'),
    path('communes/nouveau/', v.CommuneCreateView.as_view(), name='commune_create'),
    path('communes/importer/', v.commune_import, name='commune_import'),
    path('communes/exporter/', v.commune_export, name='commune_export'),
    path('communes/<uuid:pk>/editer/', v.CommuneUpdateView.as_view(), name='commune_update'),
    path('communes/<uuid:pk>/supprimer/', v.CommuneDeleteView.as_view(), name='commune_delete'),

    # Fokontany
    path('fokontany/', v.FokontanyListView.as_view(), name='fokontany_liste'),
    path('fokontany/nouveau/', v.FokontanyCreateView.as_view(), name='fokontany_create'),
    path('fokontany/importer/', v.fokontany_import, name='fokontany_import'),
    path('fokontany/exporter/', v.fokontany_export, name='fokontany_export'),
    path('fokontany/<uuid:pk>/editer/', v.FokontanyUpdateView.as_view(), name='fokontany_update'),
    path('fokontany/<uuid:pk>/supprimer/', v.FokontanyDeleteView.as_view(), name='fokontany_delete'),
]

