"""
Serializers DRF pour l'app parcours.

Convention :
- `*ReadSerializer` : lecture (objets imbriqués légers, `id` + libellé).
- `*WriteSerializer` : écriture (accepte les UUID en entrée).
- `*WorkflowSerializer` : pour les actions (`clore`, `valider`, etc.).
"""
from rest_framework import serializers

from referentiels.models import Chambre, Service, StatutLit

from .models import (
    Admission, Deces, EpisodeATU, Hospitalisation,
    Lit, MouvementPatient, Sortie, Unite,
)


# ╔════════════════════════════════════════════════════════════╗
# ║  UNITE                                                     ║
# ╚════════════════════════════════════════════════════════════╝

class UniteSerializer(serializers.ModelSerializer):
    service_nom = serializers.CharField(source='service.nom', read_only=True)
    service_code = serializers.CharField(source='service.code', read_only=True)

    class Meta:
        model = Unite
        fields = [
            'id', 'service', 'service_nom', 'service_code',
            'nom', 'code', 'description',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


# ╔════════════════════════════════════════════════════════════╗
# ║  EPISODE ATU                                               ║
# ╚════════════════════════════════════════════════════════════╝

class EpisodeATUReadSerializer(serializers.ModelSerializer):
    patient_id = serializers.UUIDField(source='visite.patient.pk', read_only=True, allow_null=True)
    patient_numero = serializers.CharField(source='visite.patient.numero_patient', read_only=True, allow_null=True)
    patient_nom_complet = serializers.SerializerMethodField()
    mode_arrivee_display = serializers.CharField(source='get_mode_arrivee_display', read_only=True)
    triage_display = serializers.CharField(source='get_triage_display', read_only=True)
    statut_episode_display = serializers.CharField(source='get_statut_episode_display', read_only=True)
    decision_display = serializers.CharField(source='get_decision_display', read_only=True)
    duree_calcul_automatique = serializers.DurationField(read_only=True)

    class Meta:
        model = EpisodeATU
        fields = [
            'id', 'visite', 'patient_id', 'patient_numero', 'patient_nom_complet',
            'patient_anonyme',
            'date_heure_arrivee', 'mode_arrivee', 'mode_arrivee_display',
            'triage', 'triage_display',
            'statut_episode', 'statut_episode_display',
            'date_heure_cloture', 'duree', 'duree_calcul_automatique',
            'raison', 'action', 'decision', 'decision_display',
            'cree_par', 'enregistrement',
            'created_at', 'updated_at',
        ]

    def get_patient_nom_complet(self, obj):
        return obj.patient.nom_complet if obj.patient else None


class EpisodeATUWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = EpisodeATU
        fields = [
            'visite', 'patient_anonyme',
            'date_heure_arrivee', 'mode_arrivee', 'triage',
            'statut_episode', 'duree', 'raison', 'action', 'decision',
            'enregistrement',
        ]

    def validate(self, attrs):
        patient_anonyme = attrs.get('patient_anonyme', False)
        visite = attrs.get('visite')
        if not patient_anonyme and not visite:
            raise serializers.ValidationError(
                "Renseignez une visite OU cochez patient_anonyme."
            )
        return attrs


class EpisodeATUWorkflowSerializer(serializers.Serializer):
    """Serializer pour POST /episodes/<id>/clore/."""
    pass  # aucune donnée requise


# ╔════════════════════════════════════════════════════════════╗
# ║  ADMISSION                                                 ║
# ╚════════════════════════════════════════════════════════════╝

class AdmissionReadSerializer(serializers.ModelSerializer):
    patient_numero = serializers.CharField(source='patient.numero_patient', read_only=True)
    patient_nom_complet = serializers.CharField(source='patient.nom_complet', read_only=True)
    service_nom = serializers.CharField(source='service.nom', read_only=True, allow_null=True)
    unite_nom = serializers.CharField(source='unite.nom', read_only=True, allow_null=True)
    type_admission_display = serializers.CharField(source='get_type_admission_display', read_only=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    visite_id = serializers.UUIDField(source='visite.pk', read_only=True, allow_null=True)

    class Meta:
        model = Admission
        fields = [
            'id', 'numero_admission',
            'patient', 'patient_numero', 'patient_nom_complet',
            'episode_atu', 'visite_id',
            'diagnostic_initial',
            'date_heure_admission', 'date_heure_validation',
            'service', 'service_nom', 'unite', 'unite_nom',
            'motif_admission', 'type_admission', 'type_admission_display',
            'statut', 'statut_display',
            'id_utilisateur_enregistreur', 'id_utilisateur_validateur',
            'id_medecin_demandeur',
            'created_at', 'updated_at',
        ]


class AdmissionWriteSerializer(serializers.ModelSerializer):
    numero_admission = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = Admission
        fields = [
            'numero_admission', 'patient', 'episode_atu',
            'diagnostic_initial', 'date_heure_admission',
            'service', 'unite', 'motif_admission',
            'type_admission', 'statut',
            'id_utilisateur_enregistreur', 'id_medecin_demandeur',
        ]


class AdmissionWorkflowSerializer(serializers.Serializer):
    """Serializer pour POST /admissions/<id>/valider/."""
    pass


# ╔════════════════════════════════════════════════════════════╗
# ║  HOSPITALISATION                                           ║
# ╚════════════════════════════════════════════════════════════╝

class HospitalisationReadSerializer(serializers.ModelSerializer):
    patient_numero = serializers.CharField(source='patient.numero_patient', read_only=True)
    patient_nom_complet = serializers.CharField(source='patient.nom_complet', read_only=True)
    service_nom = serializers.CharField(source='service.nom', read_only=True, allow_null=True)
    unite_nom = serializers.CharField(source='unite.nom', read_only=True, allow_null=True)
    chambre_numero = serializers.CharField(source='chambre.numero', read_only=True, allow_null=True)
    lit_numero = serializers.CharField(source='lit.numero_lit', read_only=True, allow_null=True)
    est_active = serializers.BooleanField(read_only=True)
    duree_sejour = serializers.DurationField(read_only=True)

    class Meta:
        model = Hospitalisation
        fields = [
            'id', 'admission', 'patient', 'patient_numero', 'patient_nom_complet',
            'date_heure_entree',
            'service', 'service_nom', 'unite', 'unite_nom',
            'chambre', 'chambre_numero', 'lit', 'lit_numero',
            'motif_hospitalisation', 'diagnostic_admission',
            'id_medecin_responsable', 'id_utilisateur_validateur',
            'date_heure_sortie', 'est_active', 'duree_sejour',
            'created_at', 'updated_at',
        ]


class HospitalisationWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hospitalisation
        fields = [
            'admission', 'patient', 'date_heure_entree',
            'service', 'unite', 'chambre', 'lit',
            'motif_hospitalisation', 'diagnostic_admission',
            'id_medecin_responsable', 'id_utilisateur_validateur',
        ]


class HospitalisationWorkflowSerializer(serializers.Serializer):
    """Serializer pour POST /hospitalisations/<id>/sortir/."""
    pass


# ╔════════════════════════════════════════════════════════════╗
# ║  LIT                                                       ║
# ╚════════════════════════════════════════════════════════════╝

class LitReadSerializer(serializers.ModelSerializer):
    service_nom = serializers.CharField(source='service.nom', read_only=True)
    chambre_numero = serializers.CharField(source='chambre.numero', read_only=True, allow_null=True)
    statut_libelle = serializers.CharField(source='statut.libelle', read_only=True, allow_null=True)
    statut_code = serializers.CharField(source='statut.code', read_only=True, allow_null=True)
    est_occupe = serializers.BooleanField(read_only=True)
    patient_affecte_numero = serializers.SerializerMethodField()

    class Meta:
        model = Lit
        fields = [
            'id', 'service', 'service_nom',
            'chambre', 'chambre_numero',
            'numero_lit',
            'statut', 'statut_libelle', 'statut_code',
            'est_occupe', 'patient_affecte_numero',
            'created_at', 'updated_at',
        ]

    def get_patient_affecte_numero(self, obj):
        p = obj.patient_affecte
        return p.numero_patient if p else None


class LitWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lit
        fields = ['service', 'chambre', 'numero_lit', 'statut']


# ╔════════════════════════════════════════════════════════════╗
# ║  MOUVEMENT PATIENT                                         ║
# ╚════════════════════════════════════════════════════════════╝

class MouvementPatientSerializer(serializers.ModelSerializer):
    type_mouvement_display = serializers.CharField(source='get_type_mouvement_display', read_only=True)
    ancien_service_nom = serializers.CharField(source='ancien_service.nom', read_only=True, allow_null=True)
    nouveau_service_nom = serializers.CharField(source='nouveau_service.nom', read_only=True, allow_null=True)
    ancienne_unite_nom = serializers.CharField(source='ancienne_unite.nom', read_only=True, allow_null=True)
    nouvelle_unite_nom = serializers.CharField(source='nouvelle_unite.nom', read_only=True, allow_null=True)
    ancien_lit_numero = serializers.CharField(source='ancien_lit.numero_lit', read_only=True, allow_null=True)
    nouveau_lit_numero = serializers.CharField(source='nouveau_lit.numero_lit', read_only=True, allow_null=True)

    class Meta:
        model = MouvementPatient
        fields = [
            'id', 'hospitalisation', 'type_mouvement', 'type_mouvement_display',
            'ancien_service', 'ancien_service_nom',
            'ancienne_unite', 'ancienne_unite_nom',
            'ancienne_chambre', 'ancien_lit', 'ancien_lit_numero',
            'nouveau_service', 'nouveau_service_nom',
            'nouvelle_unite', 'nouvelle_unite_nom',
            'nouvelle_chambre', 'nouveau_lit', 'nouveau_lit_numero',
            'motif', 'date_heure', 'id_utilisateur',
            'created_at', 'updated_at',
        ]


# ╔════════════════════════════════════════════════════════════╗
# ║  SORTIE                                                    ║
# ╚════════════════════════════════════════════════════════════╝

class SortieReadSerializer(serializers.ModelSerializer):
    patient_numero = serializers.CharField(source='patient.numero_patient', read_only=True)
    patient_nom_complet = serializers.CharField(source='patient.nom_complet', read_only=True)
    type_sortie_display = serializers.CharField(source='get_type_sortie_display', read_only=True)
    service_destinataire_nom = serializers.CharField(source='service_destinataire.nom', read_only=True, allow_null=True)

    class Meta:
        model = Sortie
        fields = [
            'id', 'patient', 'patient_numero', 'patient_nom_complet',
            'hospitalisation', 'admission',
            'type_sortie', 'type_sortie_display',
            'motif', 'note', 'diagnostic',
            'date_heure',
            'id_medecin', 'engagement',
            'service_destinataire', 'service_destinataire_nom',
            'document',
            'created_at', 'updated_at',
        ]


class SortieWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Sortie
        fields = [
            'patient', 'hospitalisation', 'admission',
            'type_sortie', 'motif', 'note', 'diagnostic',
            'date_heure', 'id_medecin', 'engagement',
            'service_destinataire', 'document',
        ]


# ╔════════════════════════════════════════════════════════════╗
# ║  DÉCÈS                                                     ║
# ╚════════════════════════════════════════════════════════════╝

class DecesReadSerializer(serializers.ModelSerializer):
    patient_numero = serializers.CharField(source='patient.numero_patient', read_only=True)
    patient_nom_complet = serializers.CharField(source='patient.nom_complet', read_only=True)
    type_cause_display = serializers.CharField(source='get_type_cause_display', read_only=True)
    manoeuvres_choisies_display = serializers.SerializerMethodField()

    class Meta:
        model = Deces
        fields = [
            'id', 'patient', 'patient_numero', 'patient_nom_complet',
            'episode_atu', 'hospitalisation',
            'date_heure_deces',
            'cause_directe', 'cause_initiale', 'cause_associee',
            'type_cause', 'type_cause_display',
            'manoeuvres_reanimation', 'manoeuvres_choisies', 'manoeuvres_choisies_display',
            'duree_reanimation',
            'autopsie_demandee', 'autopsie_realisee', 'certificat_etabli',
            'id_medecin_constat', 'id_medecin_certificateur',
            'observations', 'enregistrement',
            'created_at', 'updated_at',
        ]

    def get_manoeuvres_choisies_display(self, obj):
        from .constants import MANOEUVRE_REANIMATION_CHOICES
        mapping = dict(MANOEUVRE_REANIMATION_CHOICES)
        return [mapping.get(code, code) for code in (obj.manoeuvres_choisies or [])]


class DecesWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Deces
        fields = [
            'patient', 'episode_atu', 'hospitalisation',
            'date_heure_deces',
            'cause_directe', 'cause_initiale', 'cause_associee', 'type_cause',
            'manoeuvres_reanimation', 'manoeuvres_choisies', 'duree_reanimation',
            'autopsie_demandee', 'autopsie_realisee', 'certificat_etabli',
            'id_medecin_constat', 'id_medecin_certificateur',
            'observations', 'enregistrement',
        ]

    def validate(self, attrs):
        episode = attrs.get('episode_atu')
        hosp = attrs.get('hospitalisation')
        if not episode and not hosp:
            raise serializers.ValidationError(
                "Un décès doit être lié à un épisode ATU ou à une hospitalisation."
            )
        return attrs


