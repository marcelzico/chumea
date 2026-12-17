"""
URLs web M11 — diagnostics (contexte global).
Namespace : diagnostics_web
"""
from django.urls import path

from . import views_web as v

app_name = 'diagnostics_web'

urlpatterns = [
    # Accueil
    path('', v.accueil, name='accueil'),

    # Diagnostic consultation
    path('consultations/', v.DiagnosticConsultationListView.as_view(),
         name='diagnostic_consultation_liste'),
    path('consultations/nouveau/', v.DiagnosticConsultationCreateView.as_view(),
         name='diagnostic_consultation_create'),
    path('visites/<uuid:visite_pk>/diagnostic/nouveau/',
         v.DiagnosticConsultationCreateView.as_view(),
         name='diagnostic_consultation_create_from_visite'),
    path('consultations/<uuid:pk>/', v.DiagnosticConsultationDetailView.as_view(),
         name='diagnostic_consultation_detail'),
    path('consultations/<uuid:pk>/editer/', v.DiagnosticConsultationUpdateView.as_view(),
         name='diagnostic_consultation_update'),
    path('consultations/<uuid:pk>/supprimer/', v.DiagnosticConsultationDeleteView.as_view(),
         name='diagnostic_consultation_delete'),
    path('consultations/importer/', v.diagnostic_consultation_import,
         name='diagnostic_consultation_import'),
    path('consultations/exporter/', v.diagnostic_consultation_export,
         name='diagnostic_consultation_export'),

    # Diagnostic admission
    path('admissions/', v.DiagnosticAdmissionListView.as_view(),
         name='diagnostic_admission_liste'),
    path('admissions/nouveau/', v.DiagnosticAdmissionCreateView.as_view(),
         name='diagnostic_admission_create'),
    path('admissions/<uuid:admission_pk>/diagnostic/nouveau/',
         v.DiagnosticAdmissionCreateView.as_view(),
         name='diagnostic_admission_create_from_admission'),
    path('admissions/<uuid:pk>/', v.DiagnosticAdmissionDetailView.as_view(),
         name='diagnostic_admission_detail'),
    path('admissions/<uuid:pk>/editer/', v.DiagnosticAdmissionUpdateView.as_view(),
         name='diagnostic_admission_update'),
    path('admissions/<uuid:pk>/supprimer/', v.DiagnosticAdmissionDeleteView.as_view(),
         name='diagnostic_admission_delete'),
    path('admissions/importer/', v.diagnostic_admission_import,
         name='diagnostic_admission_import'),
    path('admissions/exporter/', v.diagnostic_admission_export,
         name='diagnostic_admission_export'),
]

