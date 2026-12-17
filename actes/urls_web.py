"""
URLs web M11 — actes (contexte global).
Namespace : actes_web
"""
from django.urls import path

from . import views_web as v

app_name = 'actes_web'

urlpatterns = [
    # Accueil
    path('', v.accueil, name='accueil'),

    # Prescription Examen Consultation (PEC)
    path('pec/', v.PrescriptionExamenConsultationListView.as_view(), name='pec_liste'),
    path('pec/nouveau/', v.PrescriptionExamenConsultationCreateView.as_view(), name='pec_create'),
    path('visites/<uuid:visite_pk>/pec/nouveau/',
         v.PrescriptionExamenConsultationCreateView.as_view(), name='pec_create_from_visite'),
    path('pec/<uuid:pk>/', v.PrescriptionExamenConsultationDetailView.as_view(), name='pec_detail'),
    path('pec/<uuid:pk>/editer/', v.PrescriptionExamenConsultationUpdateView.as_view(), name='pec_update'),
    path('pec/<uuid:pk>/supprimer/', v.PrescriptionExamenConsultationDeleteView.as_view(), name='pec_delete'),
    path('pec/importer/', v.pec_import, name='pec_import'),
    path('pec/exporter/', v.pec_export, name='pec_export'),

    # Prescription Examen Admission (PEA)
    path('pea/', v.PrescriptionExamenAdmissionListView.as_view(), name='pea_liste'),
    path('pea/nouveau/', v.PrescriptionExamenAdmissionCreateView.as_view(), name='pea_create'),
    path('admissions/<uuid:admission_pk>/pea/nouveau/',
         v.PrescriptionExamenAdmissionCreateView.as_view(), name='pea_create_from_admission'),
    path('pea/<uuid:pk>/', v.PrescriptionExamenAdmissionDetailView.as_view(), name='pea_detail'),
    path('pea/<uuid:pk>/editer/', v.PrescriptionExamenAdmissionUpdateView.as_view(), name='pea_update'),
    path('pea/<uuid:pk>/supprimer/', v.PrescriptionExamenAdmissionDeleteView.as_view(), name='pea_delete'),
    path('pea/importer/', v.pea_import, name='pea_import'),
    path('pea/exporter/', v.pea_export, name='pea_export'),

    # Résultats
    path('resultats-consultation/<uuid:pk>/editer/',
         v.ExamenItemResultatConsultationUpdateView.as_view(),
         name='resultat_consultation_update'),
    path('resultats-admission/<uuid:pk>/editer/',
         v.ExamenItemResultatAdmissionUpdateView.as_view(),
         name='resultat_admission_update'),

    # Prescription Traitement (PT)
    path('pt/', v.PrescriptionTraitementListView.as_view(), name='pt_liste'),
    path('pt/nouveau/', v.PrescriptionTraitementCreateView.as_view(), name='pt_create'),
    path('pt/<uuid:pk>/', v.PrescriptionTraitementDetailView.as_view(), name='pt_detail'),
    path('pt/<uuid:pk>/editer/', v.PrescriptionTraitementUpdateView.as_view(), name='pt_update'),
    path('pt/<uuid:pk>/supprimer/', v.PrescriptionTraitementDeleteView.as_view(), name='pt_delete'),

    # Traitement Templates (bibliothèque)
    path('templates/', v.TraitementItemTemplateListView.as_view(), name='tt_liste'),
    path('templates/nouveau/', v.TraitementItemTemplateCreateView.as_view(), name='tt_create'),
    path('templates/<uuid:pk>/', v.TraitementItemTemplateDetailView.as_view(), name='tt_detail'),
    path('templates/<uuid:pk>/editer/', v.TraitementItemTemplateUpdateView.as_view(), name='tt_update'),
    path('templates/<uuid:pk>/supprimer/', v.TraitementItemTemplateDeleteView.as_view(), name='tt_delete'),
    path('templates/importer/', v.tt_import, name='tt_import'),
    path('templates/exporter/', v.tt_export, name='tt_export'),

    # Protocoles
    path('protocoles/', v.ProtocoleListView.as_view(), name='protocole_liste'),
    path('protocoles/nouveau/', v.ProtocoleCreateView.as_view(), name='protocole_create'),
    path('protocoles/<uuid:pk>/', v.ProtocoleDetailView.as_view(), name='protocole_detail'),
    path('protocoles/<uuid:pk>/editer/', v.ProtocoleUpdateView.as_view(), name='protocole_update'),
    path('protocoles/<uuid:pk>/supprimer/', v.ProtocoleDeleteView.as_view(), name='protocole_delete'),
    path('protocoles/importer/', v.protocole_import, name='protocole_import'),
    path('protocoles/exporter/', v.protocole_export, name='protocole_export'),

    # Suivi de traitement
    path('suivi/', v.SuiviTraitementListView.as_view(), name='suivi_liste'),
    path('suivi/nouveau/', v.SuiviTraitementCreateView.as_view(), name='suivi_create'),
    path('suivi/<uuid:pk>/editer/', v.SuiviTraitementUpdateView.as_view(), name='suivi_update'),
]

