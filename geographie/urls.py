from rest_framework.routers import DefaultRouter
from .views import (
    ProvinceViewSet, RegionViewSet, DistrictViewSet,
    CommuneViewSet, FokontanyViewSet,
)

router = DefaultRouter()
router.register('provinces', ProvinceViewSet, basename='province')
router.register('regions', RegionViewSet, basename='region')
router.register('districts', DistrictViewSet, basename='district')
router.register('communes', CommuneViewSet, basename='commune')
router.register('fokontany', FokontanyViewSet, basename='fokontany')

urlpatterns = router.urls


