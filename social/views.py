from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Social
from .serializers import SocialSerializer


class SocialViewSet(viewsets.ModelViewSet):
    queryset = Social.objects.select_related('patient')
    serializer_class = SocialSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['patient', 'statut_marital', 'niveau_social', 'type_maison', 'eau']
    search_fields = ['patient__numero_patient', 'patient__nom', 'patient__prenom', 'nom_mere', 'nom_pere']
    ordering_fields = ['created_at']

    @action(detail=True, methods=['post'])
    def restaurer(self, request, pk=None):
        obj = Social.all_objects.filter(pk=pk).first()
        if not obj:
            return Response({'detail': 'Introuvable.'}, status=404)
        obj.restore()
        return Response(self.get_serializer(obj).data)
    
