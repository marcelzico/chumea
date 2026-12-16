from rest_framework import serializers

from .models import Visite, SuiviPostHospitalisation


class VisiteSerializer(serializers.ModelSerializer):
    patient_numero = serializers.CharField(source='patient.numero_patient', read_only=True)
    patient_nom_complet = serializers.CharField(source='patient.nom_complet', read_only=True)
    medecin_username = serializers.CharField(source='id_medecin.username', read_only=True)

    class Meta:
        model = Visite
        fields = [
            'id', 'patient', 'patient_numero', 'patient_nom_complet',
            'id_medecin', 'medecin_username', 'type_visite', 'date',
            'heure_debut', 'heure_fin', 'statut', 'raison', 'deroulement',
            'conclusion', 'decision', 'observation_medicale', 'diagnostic',
            'prescription', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class SuiviPostHospitalisationSerializer(serializers.ModelSerializer):
    patient_numero = serializers.CharField(source='patient.numero_patient', read_only=True)
    professionnel_username = serializers.CharField(source='id_professionnel.username', read_only=True)

    class Meta:
        model = SuiviPostHospitalisation
        fields = [
            'id', 'patient', 'patient_numero', 'hospitalisation', 'date_heure',
            'type_suivi', 'motif', 'observation_medicale', 'id_professionnel',
            'professionnel_username', 'statut', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

