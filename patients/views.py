from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Patient, PersonneContacter, DocumentPatient
from .serializers import (
    PatientSerializer, PersonneContacterSerializer, DocumentPatientSerializer,
)


class PatientViewSet(viewsets.ModelViewSet):
    queryset = Patient.objects.select_related('commune', 'fokontany')
    serializer_class = PatientSerializer
    permission_classes = [permissions.IsAuthenticated]
    search_fields = ['numero_patient', 'nom', 'prenom', 'telephone']
    filterset_fields = ['genre', 'groupe_sanguin', 'commune']
    ordering_fields = ['nom', 'prenom', 'date_naissance', 'created_at']

    @action(detail=False, methods=['get'], url_path='recherche-doublon')
    def recherche_doublon(self, request):
        """GET /api/patients/patients/recherche-doublon/?nom=&prenom=&date_naissance=&genre=&telephone="""
        qs = Patient.objects.rechercher(
            nom=request.query_params.get('nom'),
            prenom=request.query_params.get('prenom'),
            date_naissance=request.query_params.get('date_naissance') or None,
            genre=request.query_params.get('genre'),
            telephone=request.query_params.get('telephone'),
        )
        ser = self.get_serializer(qs[:20], many=True)
        return Response({'count': qs.count(), 'results': ser.data})

    @action(detail=True, methods=['post'])
    def restaurer(self, request, pk=None):
        patient = Patient.all_objects.filter(pk=pk).first()
        if not patient:
            return Response({'detail': 'Introuvable.'}, status=status.HTTP_404_NOT_FOUND)
        patient.restore()
        return Response(self.get_serializer(patient).data)


class PersonneContacterViewSet(viewsets.ModelViewSet):
    queryset = PersonneContacter.objects.select_related('patient')
    serializer_class = PersonneContacterSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['patient', 'relation', 'principal']


class DocumentPatientViewSet(viewsets.ModelViewSet):
    queryset = DocumentPatient.objects.select_related('patient')
    serializer_class = DocumentPatientSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['patient', 'contexte', 'statut']
    

