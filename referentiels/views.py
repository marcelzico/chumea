from rest_framework import viewsets, permissions

from .models import (
    Hopital, Service, Chambre, Materiel, NiveauPriorite,
    StatutLit, Module, Action,
)
from .serializers import (
    HopitalSerializer, ServiceSerializer, ChambreSerializer, MaterielSerializer,
    NiveauPrioriteSerializer, StatutLitSerializer,
    ModuleSerializer, ActionSerializer,
)


class BaseReferentielViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = []
    search_fields = []
    ordering_fields = ['created_at', 'updated_at']


class HopitalViewSet(BaseReferentielViewSet):
    queryset = Hopital.objects.all()
    serializer_class = HopitalSerializer
    search_fields = ['code', 'nom']


class ServiceViewSet(BaseReferentielViewSet):
    queryset = Service.objects.select_related('hopital')
    serializer_class = ServiceSerializer
    filterset_fields = ['hopital']
    search_fields = ['code', 'nom']


class ChambreViewSet(BaseReferentielViewSet):
    queryset = Chambre.objects.select_related('service')
    serializer_class = ChambreSerializer
    filterset_fields = ['service']
    search_fields = ['numero']


class MaterielViewSet(BaseReferentielViewSet):
    queryset = Materiel.objects.all()
    serializer_class = MaterielSerializer
    search_fields = ['code', 'nom']



class NiveauPrioriteViewSet(BaseReferentielViewSet):
    queryset = NiveauPriorite.objects.all()
    serializer_class = NiveauPrioriteSerializer
    filterset_fields = ['niveau']


class StatutLitViewSet(BaseReferentielViewSet):
    queryset = StatutLit.objects.all()
    serializer_class = StatutLitSerializer
    filterset_fields = ['statut']



class ModuleViewSet(BaseReferentielViewSet):
    queryset = Module.objects.all()
    serializer_class = ModuleSerializer
    search_fields = ['code', 'nom']


class ActionViewSet(BaseReferentielViewSet):
    queryset = Action.objects.all()
    serializer_class = ActionSerializer
    search_fields = ['code', 'nom']
    
