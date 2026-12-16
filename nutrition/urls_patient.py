from django.urls import path
from . import views_patient as v

app_name = 'nutrition_patient'

urlpatterns = [
    # Récap nutrition d'un patient (HTML ou JSON via ?format=json)
    path('<uuid:patient_pk>/', v.PatientNutritionDetailView.as_view(), name='detail'),

    # Allaitement
    path('<uuid:patient_pk>/allaitement/nouveau/', v.PatientAllaitementCreateView.as_view(), name='allaitement_create'),
    path('<uuid:patient_pk>/allaitement/<uuid:pk>/modifier/', v.PatientAllaitementUpdateView.as_view(), name='allaitement_update'),
    path('<uuid:patient_pk>/allaitement/<uuid:pk>/supprimer/', v.PatientAllaitementDeleteView.as_view(), name='allaitement_delete'),

    # Alimentation
    path('<uuid:patient_pk>/alimentation/nouveau/', v.PatientAlimentationCreateView.as_view(), name='alimentation_create'),
    path('<uuid:patient_pk>/alimentation/<uuid:pk>/supprimer/', v.PatientAlimentationDeleteView.as_view(), name='alimentation_delete'),

    # VaccinationPev
    path('<uuid:patient_pk>/vaccination-pev/nouveau/', v.PatientVaccinationPevCreateView.as_view(), name='vaccination_pev_create'),
    path('<uuid:patient_pk>/vaccination-pev/<uuid:pk>/modifier/', v.PatientVaccinationPevUpdateView.as_view(), name='vaccination_pev_update'),
    path('<uuid:patient_pk>/vaccination-pev/<uuid:pk>/supprimer/', v.PatientVaccinationPevDeleteView.as_view(), name='vaccination_pev_delete'),

    # VaccinationHorsPev
    path('<uuid:patient_pk>/vaccination-hors-pev/nouveau/', v.PatientVaccinationHorsPevCreateView.as_view(), name='vaccination_hors_pev_create'),
    path('<uuid:patient_pk>/vaccination-hors-pev/<uuid:pk>/supprimer/', v.PatientVaccinationHorsPevDeleteView.as_view(), name='vaccination_hors_pev_delete'),
]