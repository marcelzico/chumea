"""
URLs web M11 — diagnostics (contexte patient).
Namespace : diagnostics_patient_web
Préfixe : /patients/<patient_pk>/diagnostics/...
"""
from django.urls import path

from . import views_patient as v

app_name = 'diagnostics_patient'

urlpatterns = [
    # Page principale
    path('<uuid:patient_pk>/diagnostics/', v.patient_diagnostics,
         name='patient_diagnostics'),

    # Diagnostic consultation
    path('<uuid:patient_pk>/diagnostics/consultation/nouveau/',
         v.DiagnosticConsultationCreateViewPatient.as_view(),
         name='diagnostic_consultation_create'),
    path('<uuid:patient_pk>/diagnostics/visite/<uuid:visite_pk>/consultation/nouveau/',
         v.DiagnosticConsultationCreateViewPatient.as_view(),
         name='diagnostic_consultation_create_from_visite'),
    path('<uuid:patient_pk>/diagnostics/consultation/<uuid:pk>/',
         v.DiagnosticConsultationDetailViewPatient.as_view(),
         name='diagnostic_consultation_detail'),
    path('<uuid:patient_pk>/diagnostics/consultation/<uuid:pk>/editer/',
         v.DiagnosticConsultationUpdateViewPatient.as_view(),
         name='diagnostic_consultation_update'),
    path('<uuid:patient_pk>/diagnostics/consultation/<uuid:pk>/supprimer/',
         v.DiagnosticConsultationDeleteViewPatient.as_view(),
         name='diagnostic_consultation_delete'),

    # Diagnostic admission
    path('<uuid:patient_pk>/diagnostics/admission/nouveau/',
         v.DiagnosticAdmissionCreateViewPatient.as_view(),
         name='diagnostic_admission_create'),
    path('<uuid:patient_pk>/diagnostics/admission/<uuid:admission_pk>/nouveau/',
         v.DiagnosticAdmissionCreateViewPatient.as_view(),
         name='diagnostic_admission_create_from_admission'),
    path('<uuid:patient_pk>/diagnostics/admission/<uuid:pk>/',
         v.DiagnosticAdmissionDetailViewPatient.as_view(),
         name='diagnostic_admission_detail'),
    path('<uuid:patient_pk>/diagnostics/admission/<uuid:pk>/editer/',
         v.DiagnosticAdmissionUpdateViewPatient.as_view(),
         name='diagnostic_admission_update'),
    path('<uuid:patient_pk>/diagnostics/admission/<uuid:pk>/supprimer/',
         v.DiagnosticAdmissionDeleteViewPatient.as_view(),
         name='diagnostic_admission_delete'),
]

