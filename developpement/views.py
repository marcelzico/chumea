from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import (
    DeveloppementPsychomoteur, DeveloppementStaturoPonderal,
    TannerGarcon, TannerFille,
)
from .serializers import (
    DeveloppementPsychomoteurSerializer, DeveloppementStaturoPonderalSerializer,
    TannerGarconSerializer, TannerFilleSerializer,
)


class DeveloppementPsychomoteurViewSet(viewsets.ModelViewSet):
    queryset = DeveloppementPsychomoteur.objects.select_related('patient')
    serializer_class = DeveloppementPsychomoteurSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['patient', 'conclusion']
    search_fields = ['patient__numero_patient', 'patient__nom', 'patient__prenom']
    ordering_fields = ['date_evaluation', 'created_at']

    @action(detail=True, methods=['post'])
    def restaurer(self, request, pk=None):
        obj = DeveloppementPsychomoteur.all_objects.filter(pk=pk).first()
        if not obj:
            return Response({'detail': 'Introuvable.'}, status=404)
        obj.restore()
        return Response(self.get_serializer(obj).data)


class DeveloppementStaturoPonderalViewSet(viewsets.ModelViewSet):
    queryset = DeveloppementStaturoPonderal.objects.select_related('patient')
    serializer_class = DeveloppementStaturoPonderalSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['patient']
    search_fields = ['patient__numero_patient', 'patient__nom', 'patient__prenom']
    ordering_fields = ['date_mesure', 'created_at']


class TannerGarconViewSet(viewsets.ModelViewSet):
    queryset = TannerGarcon.objects.select_related('patient')
    serializer_class = TannerGarconSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['patient']
    search_fields = ['patient__numero_patient', 'patient__nom', 'patient__prenom']
    ordering_fields = ['date_evaluation', 'created_at']


class TannerFilleViewSet(viewsets.ModelViewSet):
    queryset = TannerFille.objects.select_related('patient')
    serializer_class = TannerFilleSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['patient']
    search_fields = ['patient__numero_patient', 'patient__nom', 'patient__prenom']
    ordering_fields = ['date_evaluation', 'created_at']

