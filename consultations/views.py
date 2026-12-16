from rest_framework import viewsets, filters
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Visite, SuiviPostHospitalisation
from .serializers import VisiteSerializer, SuiviPostHospitalisationSerializer


class VisiteViewSet(viewsets.ModelViewSet):
    """
    CRUD Visite + filtres : ?patient=<uuid>&type_visite=&statut=&medecin=<uuid>
    Actions : POST /api/consultations/visites/<id>/clore/
    """
    queryset = Visite.objects.select_related('patient', 'id_medecin').all()
    serializer_class = VisiteSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['patient__numero_patient', 'patient__nom', 'patient__prenom', 'raison']
    ordering_fields = ['date', 'heure_debut', 'created_at']
    ordering = ['-date', '-heure_debut']

    def get_queryset(self):
        qs = super().get_queryset()
        patient = self.request.query_params.get('patient')
        type_visite = self.request.query_params.get('type_visite')
        statut = self.request.query_params.get('statut')
        medecin = self.request.query_params.get('medecin')
        if patient:
            qs = qs.filter(patient_id=patient)
        if type_visite:
            qs = qs.filter(type_visite=type_visite)
        if statut:
            qs = qs.filter(statut=statut)
        if medecin:
            qs = qs.filter(id_medecin_id=medecin)
        return qs

    @action(detail=True, methods=['post'], url_path='clore')
    def clore(self, request, pk=None):
        visite = self.get_object()
        visite.clore(
            conclusion=request.data.get('conclusion', ''),
            decision=request.data.get('decision', ''),
        )
        return Response(self.get_serializer(visite).data)


class SuiviPostHospitalisationViewSet(viewsets.ModelViewSet):
    """
    CRUD Suivi + filtres : ?patient=<uuid>&statut=&type_suivi=&hospitalisation=<uuid>
    Actions : POST /api/consultations/suivis/<id>/realiser/, /annuler/
    """
    queryset = SuiviPostHospitalisation.objects.select_related('patient', 'id_professionnel').all()
    serializer_class = SuiviPostHospitalisationSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['patient__numero_patient', 'patient__nom', 'patient__prenom', 'motif']
    ordering_fields = ['date_heure', 'created_at']
    ordering = ['-date_heure']

    def get_queryset(self):
        qs = super().get_queryset()
        patient = self.request.query_params.get('patient')
        statut = self.request.query_params.get('statut')
        type_suivi = self.request.query_params.get('type_suivi')
        hospitalisation = self.request.query_params.get('hospitalisation')
        if patient:
            qs = qs.filter(patient_id=patient)
        if statut:
            qs = qs.filter(statut=statut)
        if type_suivi:
            qs = qs.filter(type_suivi=type_suivi)
        if hospitalisation:
            qs = qs.filter(hospitalisation_id=hospitalisation)
        return qs

    @action(detail=True, methods=['post'], url_path='realiser')
    def realiser(self, request, pk=None):
        suivi = self.get_object()
        suivi.realiser()
        return Response(self.get_serializer(suivi).data)

    @action(detail=True, methods=['post'], url_path='annuler')
    def annuler(self, request, pk=None):
        suivi = self.get_object()
        suivi.annuler()
        return Response(self.get_serializer(suivi).data)

