"""
URLs API DRF — diagnostics.
Préfixe : /api/diagnostics/

Endpoints :
- /api/diagnostics/consultations/  (CRUD)
- /api/diagnostics/admissions/     (CRUD)
"""
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register('consultations', views.DiagnosticConsultationViewSet,
                basename='diagnostic-consultation')
router.register('admissions', views.DiagnosticAdmissionViewSet,
                basename='diagnostic-admission')

urlpatterns = router.urls

