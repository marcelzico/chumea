from django.urls import path
from . import views_patient as v

app_name = 'obstetrique_patient'

urlpatterns = [
    # Grossesse
    path('patient/<uuid:patient_pk>/grossesse/nouvelle/', v.GrossessePatientCreateView.as_view(), name='grossesse_create'),
    path('patient/<uuid:patient_pk>/grossesse/<uuid:pk>/editer/', v.GrossessePatientUpdateView.as_view(), name='grossesse_update'),
    path('patient/<uuid:patient_pk>/grossesse/<uuid:pk>/supprimer/', v.GrossessePatientDeleteView.as_view(), name='grossesse_delete'),
    
    # Accouchement
    path('patient/<uuid:patient_pk>/accouchement/nouveau/', v.AccouchementPatientCreateView.as_view(), name='accouchement_create'),
    path('patient/<uuid:patient_pk>/accouchement/<uuid:pk>/editer/', v.AccouchementPatientUpdateView.as_view(), name='accouchement_update'),
    path('patient/<uuid:patient_pk>/accouchement/<uuid:pk>/supprimer/', v.AccouchementPatientDeleteView.as_view(), name='accouchement_delete'),
]

