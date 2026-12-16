from rest_framework import viewsets, permissions
from .models import DroitAcces
from .serializers import DroitAccesSerializer


class DroitAccesViewSet(viewsets.ModelViewSet):
    queryset = DroitAcces.objects.select_related('profil', 'module', 'action')
    serializer_class = DroitAccesSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['profil', 'module', 'action', 'autorise', 'portee']

