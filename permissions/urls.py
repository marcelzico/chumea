from rest_framework.routers import DefaultRouter
from .views import DroitAccesViewSet

router = DefaultRouter()
router.register('droits', DroitAccesViewSet, basename='droit')
urlpatterns = router.urls

