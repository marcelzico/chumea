from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Grossesse, Accouchement
from .serializers import GrossesseSerializer, AccouchementSerializer


class GrossesseViewSet(viewsets.ModelViewSet):
    queryset = Grossesse.objects.select_related('patient')
    serializer_class = GrossesseSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['patient', 'conclusion', 'serologie_faite']
    search_fields = ['patient__numero_patient', 'patient__nom', 'patient__prenom']
    ordering_fields = ['created_at', 'cpn_debut']

    @action(detail=True, methods=['post'])
    def restaurer(self, request, pk=None):
        obj = Grossesse.all_objects.filter(pk=pk).first()
        if not obj:
            return Response({'detail': 'Introuvable.'}, status=404)
        obj.restore()
        return Response(self.get_serializer(obj).data)


class AccouchementViewSet(viewsets.ModelViewSet):
    queryset = Accouchement.objects.select_related('patient')
    serializer_class = AccouchementSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['patient', 'voie', 'terme', 'trophie', 'presentation']
    search_fields = ['patient__numero_patient', 'patient__nom', 'patient__prenom']
    ordering_fields = ['created_at']

    @action(detail=True, methods=['post'])
    def restaurer(self, request, pk=None):
        obj = Accouchement.all_objects.filter(pk=pk).first()
        if not obj:
            return Response({'detail': 'Introuvable.'}, status=404)
        obj.restore()
        return Response(self.get_serializer(obj).data)
    

