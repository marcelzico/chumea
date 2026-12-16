from django.urls import path
from . import views_web as v

app_name = 'antecedents_web'

urlpatterns = [
    path('', v.accueil, name='accueil'),
]

# Routes générées par modèle pour rester DRY et respecter les conventions
_MODELES = [
    ('medical', 'Antécédents médicaux'),
    ('chirurgical', 'Antécédents chirurgicaux'),
    ('familial', 'Antécédents familiaux'),
    ('maladie-chronique', 'Maladies chroniques'),
    ('allergie', 'Allergies'),
]

for cle, _ in _MODELES:
    prefixe = cle.replace('-', '_')
    getter = getattr(v, f"{prefixe}_liste")
    urlpatterns += [
        path(f"{cle}/", getter, name=f"{prefixe}_liste"),
        path(f"{cle}/nouveau/", getattr(v, f"{prefixe}_create"), name=f"{prefixe}_create"),
        path(f"{cle}/importer/", getattr(v, f"{prefixe}_import"), name=f"{prefixe}_import"),
        path(f"{cle}/exporter/", getattr(v, f"{prefixe}_export"), name=f"{prefixe}_export"),
        path(f"{cle}/<uuid:pk>/", getattr(v, f"{prefixe}_detail"), name=f"{prefixe}_detail"),
        path(f"{cle}/<uuid:pk>/editer/", getattr(v, f"{prefixe}_update"), name=f"{prefixe}_update"),
        path(f"{cle}/<uuid:pk>/supprimer/", getattr(v, f"{prefixe}_delete"), name=f"{prefixe}_delete"),
    ]

