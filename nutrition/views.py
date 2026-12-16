from rest_framework import viewsets, permissions

from .models import Allaitement, Alimentation, VaccinationPev, VaccinationHorsPev
from .serializers import (
    AllaitementSerializer, AlimentationSerializer,
    VaccinationPevSerializer, VaccinationHorsPevSerializer,
)


class AllaitementViewSet(viewsets.ModelViewSet):
    queryset = Allaitement.objects.select_related('patient').all()
    serializer_class = AllaitementSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['patient', 'type_allaitement']
    search_fields = ['patient__numero_patient', 'patient__nom', 'patient__prenom']
    ordering_fields = ['created_at']


class AlimentationViewSet(viewsets.ModelViewSet):
    queryset = Alimentation.objects.select_related('patient').all()
    serializer_class = AlimentationSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['patient', 'conclusion', 'appetit']
    search_fields = ['patient__numero_patient', 'patient__nom', 'type_alimentation']
    ordering_fields = ['created_at']


class VaccinationPevViewSet(viewsets.ModelViewSet):
    queryset = VaccinationPev.objects.select_related('patient').all()
    serializer_class = VaccinationPevSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['patient', 'conclusion', 'bcg', 'sem_6', 'sem_10', 'sem_14', 'mois_9', 'mois_15']
    search_fields = ['patient__numero_patient', 'patient__nom', 'carnet_ref']
    ordering_fields = ['created_at']


class VaccinationHorsPevViewSet(viewsets.ModelViewSet):
    queryset = VaccinationHorsPev.objects.select_related('patient').all()
    serializer_class = VaccinationHorsPevSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['patient', 'date']
    search_fields = ['patient__numero_patient', 'vaccin', 'lieu', 'reference']
    ordering_fields = ['date', 'created_at']

    def perform_create(self, serializer):
        if self.request.user and self.request.user.is_authenticated:
            serializer.save(cree_par=self.request.user)
        else:
            serializer.save()

