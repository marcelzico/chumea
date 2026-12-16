from django.urls import path
from . import views_web as v

app_name = 'patients_web'

urlpatterns = [
    path('', v.accueil, name='accueil'),

    # API
    path('api/recherche-doublon/', v.api_recherche_doublon, name='api_recherche_doublon'),
    path('api/fokontany/', v.api_fokontany, name='api_fokontany'),

    # Patients
    path('patients/', v.PatientListView.as_view(), name='patient_liste'),
    path('patients/nouveau/', v.PatientCreateView.as_view(), name='patient_create'),
    path('patients/importer/', v.patient_import, name='patient_import'),
    path('patients/exporter/', v.patient_export, name='patient_export'),
    path('patients/<uuid:pk>/', v.PatientDetailView.as_view(), name='patient_detail'),
    path('patients/<uuid:pk>/editer/', v.PatientUpdateView.as_view(), name='patient_update'),
    path('patients/<uuid:pk>/supprimer/', v.PatientDeleteView.as_view(), name='patient_delete'),

    # Documents (par patient)
    path('patients/<uuid:patient_pk>/documents/nouveau/', v.DocumentPatientCreateView.as_view(), name='document_create'),
    path('documents/<uuid:pk>/editer/', v.DocumentPatientUpdateView.as_view(), name='document_update'),
    path('documents/<uuid:pk>/supprimer/', v.DocumentPatientDeleteView.as_view(), name='document_delete'),

    # Listes Contact / Document (pour import/export)
    path('contacts/', v.ContactListView.as_view(), name='contact_liste'),
    path('contacts/importer/', v.contact_import, name='contact_import'),
    path('contacts/exporter/', v.contact_export, name='contact_export'),
    path('documents/', v.DocumentListView.as_view(), name='document_liste'),
    path('documents/importer/', v.document_import, name='document_import'),
    path('documents/exporter/', v.document_export, name='document_export'),

    # Fokontany libres
    path('fokontany-libres/', v.fokontany_libres, name='fokontany_libres'),
    path('fokontany-libres/promouvoir/', v.fokontany_libre_promouvoir, name='fokontany_libre_promouvoir'),
]

