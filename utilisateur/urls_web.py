from django.urls import path
from . import views_web as v

app_name = 'utilisateur_web'

urlpatterns = [
    path('', v.accueil, name='accueil'),

    # Profils
    path('profils/', v.ProfilListView.as_view(), name='profil_liste'),
    path('profils/nouveau/', v.ProfilCreateView.as_view(), name='profil_create'),
    path('profils/importer/', v.profil_import, name='profil_import'),
    path('profils/exporter/', v.profil_export, name='profil_export'),
    path('profils/<uuid:pk>/', v.ProfilDetailView.as_view(), name='profil_detail'),
    path('profils/<uuid:pk>/editer/', v.ProfilUpdateView.as_view(), name='profil_update'),
    path('profils/<uuid:pk>/supprimer/', v.ProfilDeleteView.as_view(), name='profil_delete'),

    # Utilisateurs — vue globale
    path('utilisateurs/', v.UtilisateurListView.as_view(), name='utilisateur_liste'),
    path('utilisateurs/nouveau/', v.UtilisateurCreateView.as_view(), name='utilisateur_create'),
    path('utilisateurs/importer/', v.utilisateur_import, name='utilisateur_import'),
    path('utilisateurs/exporter/', v.utilisateur_export, name='utilisateur_export'),
    path('utilisateurs/<uuid:pk>/', v.UtilisateurDetailView.as_view(), name='utilisateur_detail'),
    path('utilisateurs/<uuid:pk>/editer/', v.UtilisateurUpdateView.as_view(), name='utilisateur_update'),
    path('utilisateurs/<uuid:pk>/mot-de-passe/', v.utilisateur_set_password, name='utilisateur_set_password'),
    path('utilisateurs/<uuid:pk>/supprimer/', v.UtilisateurDeleteView.as_view(), name='utilisateur_delete'),

    # Listes par rôle
    path('medecins/', v.MedecinListView.as_view(), name='medecin_liste'),
    path('infirmiers/', v.InfirmierListView.as_view(), name='infirmier_liste'),
    path('administrateurs/', v.AdministrateurListView.as_view(), name='administrateur_liste'),
    path('stagiaires/', v.StagiaireListView.as_view(), name='stagiaire_liste'),
    path('etudiants/', v.EtudiantListView.as_view(), name='etudiant_liste'),
    path('responsables-service/', v.ResponsableListView.as_view(), name='responsable_liste'),
]
