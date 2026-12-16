from rest_framework.routers import DefaultRouter

from .views import GrossesseViewSet, AccouchementViewSet

router = DefaultRouter()
router.register('grossesses', GrossesseViewSet, basename='grossesse')
router.register('accouchements', AccouchementViewSet, basename='accouchement')

urlpatterns = router.urls

