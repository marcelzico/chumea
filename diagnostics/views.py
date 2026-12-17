"""
Vues DRF pour l'app diagnostics.

ViewSets :
- DiagnosticConsultationViewSet (CRUD)
- DiagnosticAdmissionViewSet (CRUD)

Pas d'action workflow (les diagnostics n'ont pas de transition métier).
"""
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .filters import DiagnosticAdmissionFilter, DiagnosticConsultationFilter
from .models import DiagnosticAdmission, DiagnosticConsultation
from .serializers import (
    DiagnosticAdmissionReadSerializer, DiagnosticAdmissionWriteSerializer,
    DiagnosticConsultationReadSerializer, DiagnosticConsultationWriteSerializer,
)


class DiagnosticConsultationViewSet(viewsets.ModelViewSet):
    queryset = DiagnosticConsultation.objects.select_related(
        'patient', 'visite', 'observation', 'id_auteur',
    ).all()
    permission_classes = [IsAuthenticated]
    filterset_class = DiagnosticConsultationFilter
    search_fields = [
        'libelle', 'code_cim', 'problem_libelle',
        'patient__numero_patient', 'patient__nom', 'patient__prenom',
    ]
    ordering_fields = ['date_diagnostic', 'created_at']
    ordering = ['-date_diagnostic']

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return DiagnosticConsultationWriteSerializer
        return DiagnosticConsultationReadSerializer

    def perform_create(self, serializer):
        serializer.save(id_auteur=self.request.user)


class DiagnosticAdmissionViewSet(viewsets.ModelViewSet):
    queryset = DiagnosticAdmission.objects.select_related(
        'patient', 'admission', 'hospitalisation', 'observation', 'id_auteur',
    ).all()
    permission_classes = [IsAuthenticated]
    filterset_class = DiagnosticAdmissionFilter
    search_fields = [
        'libelle', 'code_cim', 'problem_libelle',
        'patient__numero_patient', 'patient__nom', 'patient__prenom',
        'admission__numero_admission',
    ]
    ordering_fields = ['date_diagnostic', 'version', 'created_at']
    ordering = ['-date_diagnostic']

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return DiagnosticAdmissionWriteSerializer
        return DiagnosticAdmissionReadSerializer

    def perform_create(self, serializer):
        serializer.save(id_auteur=self.request.user)
    
