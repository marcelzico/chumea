from rest_framework.routers import DefaultRouter

from .views import (
    DeveloppementPsychomoteurViewSet, DeveloppementStaturoPonderalViewSet,
    TannerGarconViewSet, TannerFilleViewSet,
)

router = DefaultRouter()
router.register('dpm', DeveloppementPsychomoteurViewSet, basename='dpm')
router.register('staturo-ponderal', DeveloppementStaturoPonderalViewSet, basename='staturo-ponderal')
router.register('tanner-garcon', TannerGarconViewSet, basename='tanner-garcon')
router.register('tanner-fille', TannerFilleViewSet, basename='tanner-fille')

urlpatterns = router.urls
