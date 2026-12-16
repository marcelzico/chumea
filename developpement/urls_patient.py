from django.urls import path
from . import views_patient as v

app_name = 'developpement_patient'

urlpatterns = [
    # DPM
    path('patient/<uuid:patient_pk>/dpm/nouveau/', v.DPMPatientCreateView.as_view(), name='dpm_create'),
    path('patient/<uuid:patient_pk>/dpm/<uuid:pk>/editer/', v.DPMPatientUpdateView.as_view(), name='dpm_update'),
    # Staturo
    path('patient/<uuid:patient_pk>/staturo/nouveau/', v.StaturoPatientCreateView.as_view(), name='staturo_create'),
    # Tanner
    path('patient/<uuid:patient_pk>/tanner-garcon/nouveau/', v.TannerGarconPatientCreateView.as_view(), name='tanner_garcon_create'),
    path('patient/<uuid:patient_pk>/tanner-fille/nouveau/', v.TannerFillePatientCreateView.as_view(), name='tanner_fille_create'),
]

