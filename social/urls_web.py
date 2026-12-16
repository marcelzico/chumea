from django.urls import path

from . import views_web as v

app_name = 'social_web'

urlpatterns = [
    path('', v.accueil, name='accueil'),

    # Fiche sociale
    path('fiches/', v.SocialListView.as_view(), name='liste'),
    path('fiches/nouvelle/', v.SocialCreateView.as_view(), name='create'),
    path('fiches/importer/', v.social_import, name='import'),
    path('fiches/exporter/', v.social_export, name='export'),
    path('fiches/<uuid:pk>/', v.SocialDetailView.as_view(), name='detail'),
    path('fiches/<uuid:pk>/editer/', v.SocialUpdateView.as_view(), name='update'),
    path('fiches/<uuid:pk>/supprimer/', v.SocialDeleteView.as_view(), name='delete'),

    # Accès par patient (depuis la fiche patient)
    path('patients/<uuid:pk>/', v.par_patient, name='par_patient'),
]

