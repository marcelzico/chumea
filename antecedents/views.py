from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .models import (
    AntecedentMedical, AntecedentChirurgical,
    AntecedentFamilial, MaladieChronique, Allergie,
)
from .serializers import (
    AntecedentMedicalSerializer, AntecedentChirurgicalSerializer,
    AntecedentFamilialSerializer, MaladieChroniqueSerializer, AllergieSerializer,
)


class _CreeParMixin:
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        if not serializer.validated_data.get('cree_par'):
            serializer.save(cree_par=self.request.user)
        else:
            serializer.save()


class AntecedentMedicalViewSet(_CreeParMixin, viewsets.ModelViewSet):
    queryset = AntecedentMedical.objects.all()
    serializer_class = AntecedentMedicalSerializer
    filterset_fields = ['patient', 'contexte']
    search_fields = ['traitement_recu', 'patient__numero_patient', 'patient__nom']
    ordering_fields = ['date_periode', 'created_at']


class AntecedentChirurgicalViewSet(_CreeParMixin, viewsets.ModelViewSet):
    queryset = AntecedentChirurgical.objects.all()
    serializer_class = AntecedentChirurgicalSerializer
    filterset_fields = ['patient']              # plus de 'contexte'
    search_fields = [
        'contexte', 'indication', 'complications',
        'patient__numero_patient', 'patient__nom',
    ]
    ordering_fields = ['date_periode', 'created_at']


class AntecedentFamilialViewSet(_CreeParMixin, viewsets.ModelViewSet):
    queryset = AntecedentFamilial.objects.all()
    serializer_class = AntecedentFamilialSerializer
    filterset_fields = ['patient']
    search_fields = ['patient__numero_patient']
    ordering_fields = ['created_at']


class MaladieChroniqueViewSet(viewsets.ModelViewSet):
    queryset = MaladieChronique.objects.all()
    serializer_class = MaladieChroniqueSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['patient']
    search_fields = ['pathologie', 'patient__numero_patient']
    ordering_fields = ['pathologie', 'connu_depuis']


class AllergieViewSet(_CreeParMixin, viewsets.ModelViewSet):
    queryset = Allergie.objects.all()
    serializer_class = AllergieSerializer
    filterset_fields = ['patient', 'statut', 'gravite', 'classification']
    search_fields = ['allergene', 'patient__numero_patient']
    ordering_fields = ['gravite', 'created_at']
    

