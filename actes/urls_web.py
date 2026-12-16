from django.urls import path
from . import views_web as v

app_name = 'actes_web'

urlpatterns = [
    path('', v.accueil, name='accueil'),

    # Prescriptions
    path('prescriptions/', v.PrescriptionListView.as_view(), name='prescription_liste'),
    path('prescriptions/nouvelle/', v.PrescriptionCreateView.as_view(), name='prescription_create'),
    path('prescriptions/<uuid:pk>/', v.PrescriptionDetailView.as_view(), name='prescription_detail'),
    path('prescriptions/<uuid:pk>/editer/', v.PrescriptionUpdateView.as_view(), name='prescription_update'),
    path('prescriptions/<uuid:pk>/supprimer/', v.PrescriptionDeleteView.as_view(), name='prescription_delete'),
    path('prescriptions/importer/', v.prescription_import, name='prescription_import'),
    path('prescriptions/exporter/', v.prescription_export, name='prescription_export'),

    # Items
    path('prescriptions/<uuid:prescription_pk>/item/nouveau/',
         v.PrescriptionItemCreateView.as_view(), name='item_create'),
    path('items/<uuid:pk>/editer/',
         v.PrescriptionItemUpdateView.as_view(), name='item_update'),
    path('items/<uuid:item_pk>/administration/nouvelle/',
         v.AdministrationCreateView.as_view(), name='administration_create'),

    # Examens
    path('examens/', v.ExamenPrescriptionListView.as_view(), name='examen_liste'),
    path('examens/nouveau/', v.ExamenPrescriptionCreateView.as_view(), name='examen_create'),
    path('examens/<uuid:pk>/', v.ExamenPrescriptionDetailView.as_view(), name='examen_detail'),
    path('examens/<uuid:pk>/editer/', v.ExamenPrescriptionUpdateView.as_view(), name='examen_update'),
    path('examens/<uuid:pk>/supprimer/', v.ExamenPrescriptionDeleteView.as_view(), name='examen_delete'),
    path('examens/<uuid:pk>/valider/', v.examen_valider, name='examen_valider'),
    path('examens/importer/', v.examen_import, name='examen_import'),
    path('examens/exporter/', v.examen_export, name='examen_export'),
]



