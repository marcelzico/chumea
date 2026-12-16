from rest_framework import viewsets, permissions
from .models import Province, Region, District, Commune, Fokontany
from .serializers import (
    ProvinceSerializer, RegionSerializer, DistrictSerializer,
    CommuneSerializer, FokontanySerializer,
)


class ProvinceViewSet(viewsets.ModelViewSet):
    queryset = Province.objects.all()
    serializer_class = ProvinceSerializer
    permission_classes = [permissions.IsAuthenticated]
    search_fields = ['code', 'nom']


class RegionViewSet(viewsets.ModelViewSet):
    queryset = Region.objects.select_related('province')
    serializer_class = RegionSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['province']
    search_fields = ['code', 'nom']


class DistrictViewSet(viewsets.ModelViewSet):
    queryset = District.objects.select_related('region')
    serializer_class = DistrictSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['region']
    search_fields = ['code', 'nom']


class CommuneViewSet(viewsets.ModelViewSet):
    queryset = Commune.objects.select_related('district')
    serializer_class = CommuneSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['district']
    search_fields = ['code', 'nom']


class FokontanyViewSet(viewsets.ModelViewSet):
    queryset = Fokontany.objects.select_related('commune')
    serializer_class = FokontanySerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['commune']
    search_fields = ['code', 'nom']
    

