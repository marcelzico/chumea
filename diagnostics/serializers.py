"""
Serializers DRF pour l'app diagnostics.
"""
from rest_framework import serializers

from .models import DiagnosticAdmission, DiagnosticConsultation


# ╔════════════════════════════════════════════════════════════╗
# ║  DIAGNOSTIC CONSULTATION                                   ║
# ╚════════════════════════════════════════════════════════════╝

class DiagnosticConsultationReadSerializer(serializers.ModelSerializer):
    patient_numero = serializers.CharField(source='patient.numero_patient', read_only=True)
    patient_nom_complet = serializers.CharField(source='patient.nom_complet', read_only=True)
    type_display = serializers.CharField(source='get_type_display', read_only=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    observation_libelle = serializers.SerializerMethodField()
    auteur_nom = serializers.SerializerMethodField()

    class Meta:
        model = DiagnosticConsultation
        fields = [
            'id',
            'patient', 'patient_numero', 'patient_nom_complet',
            'visite', 'episode_atu', 'observation', 'observation_libelle',
            'problem_libelle', 'type', 'type_display',
            'libelle', 'code_cim', 'date_diagnostic',
            'id_auteur', 'auteur_nom', 'statut', 'statut_display',
            'created_at', 'updated_at',
        ]

    def get_observation_libelle(self, obj):
        if obj.observation and hasattr(obj.observation, 'template'):
            return getattr(obj.observation.template, 'nom', str(obj.observation))
        return str(obj.observation) if obj.observation else None

    def get_auteur_nom(self, obj):
        return obj.id_auteur.get_full_name() if obj.id_auteur else None


class DiagnosticConsultationWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = DiagnosticConsultation
        fields = [
            'patient', 'visite', 'episode_atu', 'observation',
            'problem_libelle', 'type', 'libelle', 'code_cim',
            'date_diagnostic', 'id_auteur', 'statut',
        ]

    def validate(self, attrs):
        visite = attrs.get('visite')
        episode_atu = attrs.get('episode_atu')
        patient = attrs.get('patient')
        if visite and patient and visite.patient_id != patient.pk:
            raise serializers.ValidationError(
                "La visite ne correspond pas au patient."
            )
        if episode_atu and visite and episode_atu.visite_id != visite.pk:
            raise serializers.ValidationError(
                "L'épisode ATU ne correspond pas à la visite."
            )
        return attrs


# ╔════════════════════════════════════════════════════════════╗
# ║  DIAGNOSTIC ADMISSION                                      ║
# ╚════════════════════════════════════════════════════════════╝

class DiagnosticAdmissionReadSerializer(serializers.ModelSerializer):
    patient_numero = serializers.CharField(source='patient.numero_patient', read_only=True)
    patient_nom_complet = serializers.CharField(source='patient.nom_complet', read_only=True)
    type_display = serializers.CharField(source='get_type_display', read_only=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    admission_numero = serializers.CharField(source='admission.numero_admission', read_only=True)
    hospitalisation_libelle = serializers.SerializerMethodField()

    class Meta:
        model = DiagnosticAdmission
        fields = [
            'id',
            'patient', 'patient_numero', 'patient_nom_complet',
            'admission', 'admission_numero',
            'hospitalisation', 'hospitalisation_libelle',
            'observation',
            'version', 'problem_libelle',
            'type', 'type_display', 'libelle', 'code_cim',
            'date_diagnostic', 'id_auteur', 'statut', 'statut_display',
            'created_at', 'updated_at',
        ]

    def get_hospitalisation_libelle(self, obj):
        if obj.hospitalisation:
            return f"Hosp. {obj.hospitalisation.date_heure_entree:%Y-%m-%d}"
        return None


class DiagnosticAdmissionWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = DiagnosticAdmission
        fields = [
            'patient', 'admission', 'hospitalisation', 'observation',
            'version', 'problem_libelle', 'type', 'libelle', 'code_cim',
            'date_diagnostic', 'id_auteur', 'statut',
        ]

    def validate(self, attrs):
        admission = attrs.get('admission')
        hospitalisation = attrs.get('hospitalisation')
        patient = attrs.get('patient')
        if admission and patient and admission.patient_id != patient.pk:
            raise serializers.ValidationError(
                "L'admission ne correspond pas au patient."
            )
        if hospitalisation and admission and hospitalisation.admission_id != admission.pk:
            raise serializers.ValidationError(
                "L'hospitalisation ne correspond pas à l'admission."
            )
        return attrs


