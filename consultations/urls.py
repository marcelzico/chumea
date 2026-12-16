from django.urls import path, include
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r'visites', views.VisiteViewSet, basename='visite')
router.register(r'suivis', views.SuiviPostHospitalisationViewSet, basename='suivi')

app_name = 'consultations_api'

urlpatterns = [
    path('', include(router.urls)),
]

