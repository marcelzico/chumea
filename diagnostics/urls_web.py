from django.urls import path
from . import views_web as v

app_name = 'diagnostics_web'

urlpatterns = [
    path('', v.accueil, name='accueil'),
    path('liste/', v.DiagnosticListView.as_view(), name='diagnostic_liste'),
    path('nouveau/', v.DiagnosticCreateView.as_view(), name='diagnostic_create'),
    path('<uuid:pk>/', v.DiagnosticDetailView.as_view(), name='diagnostic_detail'),
    path('<uuid:pk>/editer/', v.DiagnosticUpdateView.as_view(), name='diagnostic_update'),
    path('<uuid:pk>/supprimer/', v.DiagnosticDeleteView.as_view(), name='diagnostic_delete'),
    path('importer/', v.diagnostic_import, name='diagnostic_import'),
    path('exporter/', v.diagnostic_export, name='diagnostic_export'),
]

