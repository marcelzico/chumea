"""
URLs web M12 — consultations (contexte patient).
Namespace : consultations_patient
Préfixe : /patients/<patient_pk>/consultations/...
"""
from django.urls import path

from . import views_patient as v

app_name = 'consultations_patient'

urlpatterns = [
    # Page principale
    path('<uuid:patient_pk>/consultations/', v.patient_consultations,
         name='patient_consultations'),

    # Visite
    path('<uuid:patient_pk>/consultations/visite/nouvelle/',
         v.VisiteCreateViewPatient.as_view(), name='visite_create'),
    path('<uuid:patient_pk>/consultations/visite/<uuid:pk>/',
         v.VisiteDetailViewPatient.as_view(), name='visite_detail'),
    path('<uuid:patient_pk>/consultations/visite/<uuid:pk>/editer/',
         v.VisiteUpdateViewPatient.as_view(), name='visite_update'),
    path('<uuid:patient_pk>/consultations/visite/<uuid:pk>/supprimer/',
         v.VisiteDeleteViewPatient.as_view(), name='visite_delete'),
    path('<uuid:patient_pk>/consultations/visite/<uuid:pk>/clore/',
         v.visite_clore_patient, name='visite_clore'),

    # Suivi
    path('<uuid:patient_pk>/consultations/suivi/nouveau/',
         v.SuiviCreateViewPatient.as_view(), name='suivi_create'),
    path('<uuid:patient_pk>/consultations/suivi/<uuid:pk>/',
         v.SuiviDetailViewPatient.as_view(), name='suivi_detail'),
    path('<uuid:patient_pk>/consultations/suivi/<uuid:pk>/editer/',
         v.SuiviUpdateViewPatient.as_view(), name='suivi_update'),
    path('<uuid:patient_pk>/consultations/suivi/<uuid:pk>/supprimer/',
         v.SuiviDeleteViewPatient.as_view(), name='suivi_delete'),
]

