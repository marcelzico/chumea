"""
URLs API DRF — parcours.
Préfixe : /api/parcours/

Endpoints :
- /api/parcours/unites/                         (CRUD)
- /api/parcours/episodes/                       (CRUD + POST /<id>/clore/)
- /api/parcours/admissions/                     (CRUD + POST /<id>/valider/)
- /api/parcours/hospitalisations/               (CRUD + POST /<id>/sortir/)
- /api/parcours/lits/                           (CRUD)
- /api/parcours/mouvements/                     (CRUD)
- /api/parcours/sorties/                        (CRUD)
- /api/parcours/deces/                          (CRUD)
"""
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register('unites', views.UniteViewSet, basename='unite')
router.register('episodes', views.EpisodeATUViewSet, basename='episode-atu')
router.register('admissions', views.AdmissionViewSet, basename='admission')
router.register('hospitalisations', views.HospitalisationViewSet, basename='hospitalisation')
router.register('lits', views.LitViewSet, basename='lit')
router.register('mouvements', views.MouvementPatientViewSet, basename='mouvement')
router.register('sorties', views.SortieViewSet, basename='sortie')
router.register('deces', views.DecesViewSet, basename='deces')

urlpatterns = router.urls