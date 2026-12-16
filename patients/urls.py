from rest_framework.routers import DefaultRouter
from .views import PatientViewSet, PersonneContacterViewSet, DocumentPatientViewSet

router = DefaultRouter()
router.register('patients', PatientViewSet, basename='patient')
router.register('contacts', PersonneContacterViewSet, basename='contact')
router.register('documents', DocumentPatientViewSet, basename='document')

urlpatterns = router.urls

