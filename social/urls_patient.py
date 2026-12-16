from django.urls import path
from . import views_patient as v

app_name = 'social_patient'

urlpatterns = [
    path('patient/<uuid:patient_pk>/fiche/nouvelle/', v.SocialPatientCreateView.as_view(), name='create'),
    path('patient/<uuid:patient_pk>/fiche/<uuid:pk>/editer/', v.SocialPatientUpdateView.as_view(), name='update'),
]
