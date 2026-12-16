from django.urls import path
from . import views_web as v

app_name = 'referentiels_web'

urlpatterns = [
    path('', v.accueil, name='accueil'),

    # API cascading
    path('api/services/', v.api_services, name='api_services'),
    path('api/chambres/', v.api_chambres, name='api_chambres'),

    # Hôpitaux
    path('hopitaux/', v.HopitalListView.as_view(), name='hopital_liste'),
    path('hopitaux/nouveau/', v.HopitalCreateView.as_view(), name='hopital_create'),
    path('hopitaux/importer/', v.hopital_import, name='hopital_import'),
    path('hopitaux/exporter/', v.hopital_export, name='hopital_export'),
    path('hopitaux/<uuid:pk>/', v.HopitalDetailView.as_view(), name='hopital_detail'),
    path('hopitaux/<uuid:pk>/editer/', v.HopitalUpdateView.as_view(), name='hopital_update'),
    path('hopitaux/<uuid:pk>/supprimer/', v.HopitalDeleteView.as_view(), name='hopital_delete'),

    # Services
    path('services/', v.ServiceListView.as_view(), name='service_liste'),
    path('services/nouveau/', v.ServiceCreateView.as_view(), name='service_create'),
    path('services/importer/', v.service_import, name='service_import'),
    path('services/exporter/', v.service_export, name='service_export'),
    path('services/<uuid:pk>/', v.ServiceDetailView.as_view(), name='service_detail'),
    path('services/<uuid:pk>/editer/', v.ServiceUpdateView.as_view(), name='service_update'),
    path('services/<uuid:pk>/supprimer/', v.ServiceDeleteView.as_view(), name='service_delete'),

    # Chambres
    path('chambres/', v.ChambreListView.as_view(), name='chambre_liste'),
    path('chambres/nouveau/', v.ChambreCreateView.as_view(), name='chambre_create'),
    path('chambres/importer/', v.chambre_import, name='chambre_import'),
    path('chambres/exporter/', v.chambre_export, name='chambre_export'),
    path('chambres/<uuid:pk>/editer/', v.ChambreUpdateView.as_view(), name='chambre_update'),
    path('chambres/<uuid:pk>/supprimer/', v.ChambreDeleteView.as_view(), name='chambre_delete'),

    # Matériels
    path('materiels/', v.MaterielListView.as_view(), name='materiel_liste'),
    path('materiels/nouveau/', v.MaterielCreateView.as_view(), name='materiel_create'),
    path('materiels/importer/', v.materiel_import, name='materiel_import'),
    path('materiels/exporter/', v.materiel_export, name='materiel_export'),
    path('materiels/<uuid:pk>/editer/', v.MaterielUpdateView.as_view(), name='materiel_update'),
    path('materiels/<uuid:pk>/supprimer/', v.MaterielDeleteView.as_view(), name='materiel_delete'),

    # Niveaux de priorité
    path('niveaux-priorite/', v.NiveauPrioriteListView.as_view(), name='niveau_liste'),
    path('niveaux-priorite/nouveau/', v.NiveauCreateView.as_view(), name='niveau_create'),
    path('niveaux-priorite/importer/', v.niveau_import, name='niveau_import'),
    path('niveaux-priorite/exporter/', v.niveau_export, name='niveau_export'),
    path('niveaux-priorite/<uuid:pk>/editer/', v.NiveauUpdateView.as_view(), name='niveau_update'),
    path('niveaux-priorite/<uuid:pk>/supprimer/', v.NiveauDeleteView.as_view(), name='niveau_delete'),

    # Statuts de lit
    path('statuts-lit/', v.StatutLitListView.as_view(), name='statut_liste'),
    path('statuts-lit/nouveau/', v.StatutCreateView.as_view(), name='statut_create'),
    path('statuts-lit/importer/', v.statut_import, name='statut_import'),
    path('statuts-lit/exporter/', v.statut_export, name='statut_export'),
    path('statuts-lit/<uuid:pk>/editer/', v.StatutUpdateView.as_view(), name='statut_update'),
    path('statuts-lit/<uuid:pk>/supprimer/', v.StatutDeleteView.as_view(), name='statut_delete'),

    # Modules
    path('modules/', v.ModuleListView.as_view(), name='module_liste'),
    path('modules/nouveau/', v.ModuleCreateView.as_view(), name='module_create'),
    path('modules/importer/', v.module_import, name='module_import'),
    path('modules/exporter/', v.module_export, name='module_export'),
    path('modules/<uuid:pk>/editer/', v.ModuleUpdateView.as_view(), name='module_update'),
    path('modules/<uuid:pk>/supprimer/', v.ModuleDeleteView.as_view(), name='module_delete'),

    # Actions
    path('actions/', v.ActionListView.as_view(), name='action_liste'),
    path('actions/nouveau/', v.ActionCreateView.as_view(), name='action_create'),
    path('actions/importer/', v.action_import, name='action_import'),
    path('actions/exporter/', v.action_export, name='action_export'),
    path('actions/<uuid:pk>/editer/', v.ActionUpdateView.as_view(), name='action_update'),
    path('actions/<uuid:pk>/supprimer/', v.ActionDeleteView.as_view(), name='action_delete'),
]
