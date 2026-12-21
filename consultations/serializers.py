"""
Serializers DRF pour l'app consultations.
"""
from rest_framework import serializers

from .models import SuiviPostHospitalisation, Visite


# ╔════════════════════════════════════════════════════════════╗
# ║  VISITE                                                    ║
# ╚════════════════════════════════════════════════════════════╝

class VisiteReadSerializer(serializers.ModelSerializer):
    patient_numero = serializers.CharField(source='patient.numero_patient', read_only=True)
    patient_nom_complet = serializers.CharField(source='patient.nom_complet', read_only=True)
    type_visite_display = serializers.CharField(source='get_type_visite_display', read_only=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    decision_display = serializers.CharField(source='get_decision_display', read_only=True)
    medecin_nom = serializers.SerializerMethodField()

    class Meta:
        model = Visite
        fields = [
            'id', 'patient', 'patient_numero', 'patient_nom_complet',
            'id_medecin', 'medecin_nom',
            'type_visite', 'type_visite_display',
            'date', 'heure_debut', 'heure_fin',
            'statut', 'statut_display',
            'raison', 'deroulement', 'conclusion',
            'decision', 'decision_display',
            'fichier',
            'created_at', 'updated_at',
        ]

    def get_medecin_nom(self, obj):
        return obj.id_medecin.get_full_name() if obj.id_medecin else None


class VisiteWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Visite
        fields = [
            'patient', 'id_medecin', 'type_visite',
            'date', 'heure_debut', 'heure_fin', 'statut',
            'raison', 'deroulement', 'conclusion', 'decision',
            'fichier',
        ]


# ╔════════════════════════════════════════════════════════════╗
# ║  SUIVI POST-HOSPITALISATION                                ║
# ╚════════════════════════════════════════════════════════════╝

class SuiviPostHospitalisationSerializer(serializers.ModelSerializer):
    patient_numero = serializers.CharField(source='patient.numero_patient', read_only=True)
    type_suivi_display = serializers.CharField(source='get_type_suivi_display', read_only=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)

    class Meta:
        model = SuiviPostHospitalisation
        fields = [
            'id', 'patient', 'patient_numero',
            'hospitalisation', 'date_heure',
            'type_suivi', 'type_suivi_display',
            'motif', 'observation_medicale',
            'id_professionnel',
            'statut', 'statut_display',
            'fichier',
            'created_at', 'updated_at',
        ]

    def validate(self, attrs):
        hosp = attrs.get('hospitalisation')
        obs = attrs.get('observation_medicale')
        if not hosp and not obs:
            raise serializers.ValidationError(
                "Renseigner au moins une hospitalisation ou une observation médicale."
            )
        return attrs


