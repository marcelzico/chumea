"""
URLs API DRF — consultations.
Préfixe : /api/consultations/

Endpoints :
- /api/consultations/visites/    (CRUD + POST /<id>/clore/)
- /api/consultations/suivis/     (CRUD + POST /<id>/realiser/ + POST /<id>/annuler/)
"""
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register('visites', views.VisiteViewSet, basename='visite')
router.register('suivis', views.SuiviPostHospitalisationViewSet, basename='suivi')

urlpatterns = router.urls

