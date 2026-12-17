"""
Serializers DRF pour l'app actes.

14 modèles → 14 serializers (Read + Write pour les modèles principaux).
"""
from rest_framework import serializers

from .models import (
    ExamenItemAdmission, ExamenItemConsultation,
    ExamenItemResultatAdmission, ExamenItemResultatConsultation,
    PrelevementExamenAdmission, PrelevementExamenConsultation,
    PrescriptionExamenAdmission, PrescriptionExamenConsultation,
    PrescriptionTraitement, Protocole, ProtocoleItem,
    SuiviTraitement, TraitementItemInstance, TraitementItemTemplate,
)


# ╔════════════════════════════════════════════════════════════╗
# ║  PRESCRIPTION EXAMEN CONSULTATION                          ║
# ╚════════════════════════════════════════════════════════════╝

class PrescriptionExamenConsultationReadSerializer(serializers.ModelSerializer):
    patient_numero = serializers.CharField(source='patient.numero_patient', read_only=True)
    patient_nom_complet = serializers.CharField(source='patient.nom_complet', read_only=True)
    type_examen_display = serializers.CharField(source='get_type_examen_display', read_only=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    service_destinataire_nom = serializers.CharField(
        source='service_destinataire.nom', read_only=True, allow_null=True,
    )
    items = ExamenItemConsultationReadSerializer(many=True, read_only=True)

    class Meta:
        model = PrescriptionExamenConsultation
        fields = [
            'id', 'patient', 'patient_numero', 'patient_nom_complet',
            'visite', 'episode_atu',
            'type_examen', 'type_examen_display',
            'indication', 'date_heure_prescription',
            'id_prescripteur', 'service_destinataire', 'service_destinataire_nom',
            'statut', 'statut_display', 'urgent', 'livre', 'document_associe',
            'items',
            'created_at', 'updated_at',
        ]


class PrescriptionExamenConsultationWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = PrescriptionExamenConsultation
        fields = [
            'patient', 'visite', 'episode_atu',
            'type_examen', 'indication', 'date_heure_prescription',
            'id_prescripteur', 'service_destinataire',
            'statut', 'urgent', 'livre', 'document_associe',
        ]

    def validate(self, attrs):
        visite = attrs.get('visite')
        episode_atu = attrs.get('episode_atu')
        patient = attrs.get('patient')
        if visite and patient and visite.patient_id != patient.pk:
            raise serializers.ValidationError("La visite ne correspond pas au patient.")
        if episode_atu and visite and episode_atu.visite_id != visite.pk:
            raise serializers.ValidationError("L'épisode ATU ne correspond pas à la visite.")
        return attrs


class ExamenItemConsultationReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExamenItemConsultation
        fields = ['id', 'prescription', 'nom', 'description']


class ExamenItemConsultationWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExamenItemConsultation
        fields = ['prescription', 'nom', 'description']


# ╔════════════════════════════════════════════════════════════╗
# ║  PRESCRIPTION EXAMEN ADMISSION                             ║
# ╚════════════════════════════════════════════════════════════╝

class PrescriptionExamenAdmissionReadSerializer(serializers.ModelSerializer):
    patient_numero = serializers.CharField(source='patient.numero_patient', read_only=True)
    patient_nom_complet = serializers.CharField(source='patient.nom_complet', read_only=True)
    type_examen_display = serializers.CharField(source='get_type_examen_display', read_only=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    admission_numero = serializers.CharField(source='admission.numero_admission', read_only=True)
    service_destinataire_nom = serializers.CharField(
        source='service_destinataire.nom', read_only=True, allow_null=True,
    )
    items = ExamenItemAdmissionReadSerializer(many=True, read_only=True)

    class Meta:
        model = PrescriptionExamenAdmission
        fields = [
            'id', 'patient', 'patient_numero', 'patient_nom_complet',
            'admission', 'admission_numero', 'hospitalisation',
            'type_examen', 'type_examen_display',
            'indication', 'date_heure_prescription',
            'id_prescripteur', 'service_destinataire', 'service_destinataire_nom',
            'statut', 'statut_display', 'urgent', 'livre', 'document_associe',
            'items',
            'created_at', 'updated_at',
        ]


class PrescriptionExamenAdmissionWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = PrescriptionExamenAdmission
        fields = [
            'patient', 'admission', 'hospitalisation',
            'type_examen', 'indication', 'date_heure_prescription',
            'id_prescripteur', 'service_destinataire',
            'statut', 'urgent', 'livre', 'document_associe',
        ]

    def validate(self, attrs):
        admission = attrs.get('admission')
        hospitalisation = attrs.get('hospitalisation')
        patient = attrs.get('patient')
        if admission and patient and admission.patient_id != patient.pk:
            raise serializers.ValidationError("L'admission ne correspond pas au patient.")
        if hospitalisation and admission and hospitalisation.admission_id != admission.pk:
            raise serializers.ValidationError("L'hospitalisation ne correspond pas à l'admission.")
        return attrs


class ExamenItemAdmissionReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExamenItemAdmission
        fields = ['id', 'prescription', 'nom', 'description']


class ExamenItemAdmissionWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExamenItemAdmission
        fields = ['prescription', 'nom', 'description']


# ╔════════════════════════════════════════════════════════════╗
# ║  RÉSULTATS                                                 ║
# ╚════════════════════════════════════════════════════════════╝

class ExamenItemResultatConsultationSerializer(serializers.ModelSerializer):
    interpretation_display = serializers.CharField(
        source='get_interpretation_display', read_only=True,
    )

    class Meta:
        model = ExamenItemResultatConsultation
        fields = [
            'id', 'examen_item', 'valeur', 'valeurs_reference',
            'interpretation', 'interpretation_display',
            'conclusion', 'date_resultat', 'resultat_provisoire',
            'id_professionnel_validateur', 'date_validation',
            'document_associe',
            'created_at', 'updated_at',
        ]


class ExamenItemResultatAdmissionSerializer(serializers.ModelSerializer):
    interpretation_display = serializers.CharField(
        source='get_interpretation_display', read_only=True,
    )

    class Meta:
        model = ExamenItemResultatAdmission
        fields = [
            'id', 'examen_item', 'valeur', 'valeurs_reference',
            'interpretation', 'interpretation_display',
            'conclusion', 'date_resultat', 'resultat_provisoire',
            'id_professionnel_validateur', 'date_validation',
            'document_associe',
            'created_at', 'updated_at',
        ]


# ╔════════════════════════════════════════════════════════════╗
# ║  PRÉLÈVEMENTS                                              ║
# ╚════════════════════════════════════════════════════════════╝

class PrelevementExamenConsultationSerializer(serializers.ModelSerializer):
    type_prelevement_display = serializers.CharField(
        source='get_type_prelevement_display', read_only=True,
    )

    class Meta:
        model = PrelevementExamenConsultation
        fields = [
            'id', 'prescription', 'type_prelevement', 'type_prelevement_display',
            'date_heure', 'id_professionnel', 'notes',
            'created_at', 'updated_at',
        ]


class PrelevementExamenAdmissionSerializer(serializers.ModelSerializer):
    type_prelevement_display = serializers.CharField(
        source='get_type_prelevement_display', read_only=True,
    )

    class Meta:
        model = PrelevementExamenAdmission
        fields = [
            'id', 'prescription', 'type_prelevement', 'type_prelevement_display',
            'date_heure', 'id_professionnel', 'notes',
            'created_at', 'updated_at',
        ]


# ╔════════════════════════════════════════════════════════════╗
# ║  PRESCRIPTION TRAITEMENT                                   ║
# ╚════════════════════════════════════════════════════════════╝

class PrescriptionTraitementReadSerializer(serializers.ModelSerializer):
    patient_numero = serializers.CharField(source='patient.numero_patient', read_only=True)
    patient_nom_complet = serializers.CharField(source='patient.nom_complet', read_only=True)
    type_ajustement_display = serializers.CharField(
        source='get_type_ajustement_display', read_only=True,
    )
    protocole_source_nom = serializers.CharField(
        source='protocole_source.nom', read_only=True, allow_null=True,
    )
    items = TraitementItemInstanceSerializer(many=True, read_only=True)

    class Meta:
        model = PrescriptionTraitement
        fields = [
            'id', 'patient', 'patient_numero', 'patient_nom_complet',
            'visite', 'episode_atu', 'admission', 'hospitalisation',
            'version', 'type_ajustement', 'type_ajustement_display',
            'motif_ajustement', 'date_heure',
            'id_prescripteur', 'indication', 'notes_cliniques',
            'protocole_source', 'protocole_source_nom',
            'items',
            'created_at', 'updated_at',
        ]


class PrescriptionTraitementWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = PrescriptionTraitement
        fields = [
            'patient', 'visite', 'episode_atu', 'admission', 'hospitalisation',
            'version', 'type_ajustement', 'motif_ajustement',
            'date_heure', 'id_prescripteur',
            'indication', 'notes_cliniques', 'protocole_source',
        ]

    def validate(self, attrs):
        contextes = [attrs.get('visite'), attrs.get('episode_atu'),
                     attrs.get('admission'), attrs.get('hospitalisation')]
        if sum(1 for c in contextes if c) == 0:
            raise serializers.ValidationError(
                "Renseigner au moins un contexte (visite, ATU, admission ou hospitalisation)."
            )
        return attrs


# ╔════════════════════════════════════════════════════════════╗
# ║  TRAITEMENT TEMPLATE                                       ║
# ╚════════════════════════════════════════════════════════════╝

class TraitementItemTemplateSerializer(serializers.ModelSerializer):
    type_display = serializers.CharField(source='get_type_display', read_only=True)
    forme_galenique_display = serializers.CharField(
        source='get_forme_galenique_display', read_only=True,
    )
    categorie_display = serializers.CharField(source='get_categorie_display', read_only=True)

    class Meta:
        model = TraitementItemTemplate
        fields = [
            'id', 'nom', 'type', 'type_display',
            'forme_galenique', 'forme_galenique_display',
            'dosage', 'administration_route', 'frequence_code', 'frequence',
            'duree', 'instructions',
            'categorie', 'categorie_display',
            'version', 'est_actif', 'est_par_defaut',
            'created_at', 'updated_at',
        ]


# ╔════════════════════════════════════════════════════════════╗
# ║  PROTOCOLE                                                 ║
# ╚════════════════════════════════════════════════════════════╝

class ProtocoleItemSerializer(serializers.ModelSerializer):
    template_nom = serializers.CharField(source='template.nom', read_only=True)

    class Meta:
        model = ProtocoleItem
        fields = ['id', 'protocole', 'template', 'template_nom', 'ordre', 'ajustable']


class ProtocoleSerializer(serializers.ModelSerializer):
    categorie_display = serializers.CharField(source='get_categorie_display', read_only=True)
    items = ProtocoleItemSerializer(many=True, read_only=True)

    class Meta:
        model = Protocole
        fields = [
            'id', 'nom', 'description', 'categorie', 'categorie_display',
            'est_actif', 'items',
            'created_at', 'updated_at',
        ]


# ╔════════════════════════════════════════════════════════════╗
# ║  TRAITEMENT INSTANCE                                       ║
# ╚════════════════════════════════════════════════════════════╝

class TraitementItemInstanceSerializer(serializers.ModelSerializer):
    type_display = serializers.CharField(source='get_type_display', read_only=True)
    template_source_nom = serializers.CharField(
        source='template_source.nom', read_only=True, allow_null=True,
    )

    class Meta:
        model = TraitementItemInstance
        fields = [
            'id', 'prescription', 'template_source', 'template_source_nom',
            'type', 'type_display', 'nom', 'forme_galenique', 'dosage',
            'administration_route', 'frequence_code', 'frequence',
            'duree', 'quantite',
            'date_debut', 'date_fin', 'instructions',
            'symptomatique', 'etiologique',
            'created_at', 'updated_at',
        ]


# ╔════════════════════════════════════════════════════════════╗
# ║  SUIVI TRAITEMENT                                          ║
# ╚════════════════════════════════════════════════════════════╝

class SuiviTraitementSerializer(serializers.ModelSerializer):
    type_suivi_display = serializers.CharField(
        source='get_type_suivi_display', read_only=True,
    )
    item_nom = serializers.CharField(source='item_instance.nom', read_only=True)

    class Meta:
        model = SuiviTraitement
        fields = [
            'id', 'item_instance', 'item_nom',
            'type_suivi', 'type_suivi_display',
            'date_heure_prevue', 'date_heure_effective',
            'pris', 'id_professionnel', 'notes', 'effet_indesirable',
            'created_at', 'updated_at',
        ]

