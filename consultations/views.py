"""
Vues DRF pour l'app consultations.

ViewSets :
- VisiteViewSet (CRUD + POST /<id>/clore/)
- SuiviPostHospitalisationViewSet (CRUD + POST /<id>/realiser/ + POST /<id>/annuler/)
"""
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .filters import SuiviPostHospitalisationFilter, VisiteFilter
from .models import SuiviPostHospitalisation, Visite
from .serializers import (
    SuiviPostHospitalisationSerializer,
    VisiteReadSerializer, VisiteWriteSerializer,
)


class VisiteViewSet(viewsets.ModelViewSet):
    queryset = Visite.objects.select_related('patient', 'id_medecin').all()
    permission_classes = [IsAuthenticated]
    filterset_class = VisiteFilter
    search_fields = [
        'patient__numero_patient', 'patient__nom', 'patient__prenom',
        'raison', 'conclusion',
    ]
    ordering_fields = ['date', 'heure_debut', 'created_at']
    ordering = ['-date', '-heure_debut']

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return VisiteWriteSerializer
        return VisiteReadSerializer

    def perform_create(self, serializer):
        serializer.save()

    @action(detail=True, methods=['post'], url_path='clore')
    def clore(self, request, pk=None):
        visite = self.get_object()
        if visite.statut == 'terminee':
            return Response(
                {'detail': 'Visite déjà terminée.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        conclusion = request.data.get('conclusion', '')
        decision = request.data.get('decision', '')
        visite.clore(conclusion=conclusion, decision=decision)
        return Response(VisiteReadSerializer(visite).data)


class SuiviPostHospitalisationViewSet(viewsets.ModelViewSet):
    queryset = SuiviPostHospitalisation.objects.select_related(
        'patient', 'hospitalisation', 'observation_medicale', 'id_professionnel',
    ).all()
    serializer_class = SuiviPostHospitalisationSerializer
    permission_classes = [IsAuthenticated]
    filterset_class = SuiviPostHospitalisationFilter
    search_fields = [
        'patient__numero_patient', 'patient__nom', 'motif',
    ]
    ordering_fields = ['date_heure', 'created_at']
    ordering = ['-date_heure']

    def perform_create(self, serializer):
        serializer.save(id_professionnel=self.request.user)

    @action(detail=True, methods=['post'], url_path='realiser')
    def realiser(self, request, pk=None):
        suivi = self.get_object()
        if suivi.statut == 'realise':
            return Response(
                {'detail': 'Suivi déjà réalisé.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        suivi.realiser()
        return Response(SuiviPostHospitalisationSerializer(suivi).data)

    @action(detail=True, methods=['post'], url_path='annuler')
    def annuler(self, request, pk=None):
        suivi = self.get_object()
        if suivi.statut == 'annule':
            return Response(
                {'detail': 'Suivi déjà annulé.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        suivi.annuler()
        return Response(SuiviPostHospitalisationSerializer(suivi).data)


