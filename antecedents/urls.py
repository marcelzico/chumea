from rest_framework.routers import DefaultRouter

from . import views

app_name = 'antecedents_api'

router = DefaultRouter()
router.register(r'medicaux', views.AntecedentMedicalViewSet, basename='antecedent-medical')
router.register(r'chirurgicaux', views.AntecedentChirurgicalViewSet, basename='antecedent-chirurgical')
router.register(r'familiaux', views.AntecedentFamilialViewSet, basename='antecedent-familial')
router.register(r'maladies-chroniques', views.MaladieChroniqueViewSet, basename='maladie-chronique')
router.register(r'allergies', views.AllergieViewSet, basename='allergie')

urlpatterns = router.urls


