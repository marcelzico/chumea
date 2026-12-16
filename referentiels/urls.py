from rest_framework.routers import DefaultRouter

from .views import (
    HopitalViewSet, ServiceViewSet, ChambreViewSet, MaterielViewSet,
    NiveauPrioriteViewSet, StatutLitViewSet,
    ModuleViewSet, ActionViewSet,
)

router = DefaultRouter()
router.register('hopitaux', HopitalViewSet, basename='hopital')
router.register('services', ServiceViewSet, basename='service')
router.register('chambres', ChambreViewSet, basename='chambre')
router.register('materiels', MaterielViewSet, basename='materiel')
router.register('niveaux-priorite', NiveauPrioriteViewSet, basename='niveau-priorite')
router.register('statuts-lit', StatutLitViewSet, basename='statut-lit')
router.register('modules', ModuleViewSet, basename='module')
router.register('actions', ActionViewSet, basename='action')

urlpatterns = router.urls

