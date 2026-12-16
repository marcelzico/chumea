from rest_framework.routers import DefaultRouter
from .views import (
    AllaitementViewSet, AlimentationViewSet,
    VaccinationPevViewSet, VaccinationHorsPevViewSet,
)

router = DefaultRouter()
router.register('allaitements', AllaitementViewSet, basename='allaitement')
router.register('alimentations', AlimentationViewSet, basename='alimentation')
router.register('vaccinations-pev', VaccinationPevViewSet, basename='vaccination-pev')
router.register('vaccinations-hors-pev', VaccinationHorsPevViewSet, basename='vaccination-hors-pev')

urlpatterns = router.urls

