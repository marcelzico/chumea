from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path('admin/', admin.site.urls),

    # API
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/auth/', include('utilisateur.urls_api')),
    path('api/referentiels/', include('referentiels.urls')),
    path('api/permissions/', include('permissions.urls')),
    path('api/geographie/', include('geographie.urls')),
    path('api/patients/', include('patients.urls')),
    path('api/antecedents/', include('antecedents.urls')),
    path('api/nutrition/', include('nutrition.urls')),
    path('api/obsetrique/', include('obstetrique.urls')),
    path('api/social/', include('social.urls')),
    path('api/developpement/', include('developpement.urls')),
    path("api/observations/", include("observations.urls")),
    path('api/consultations/', include('consultations.urls')),
    path('api/parcours/', include("parcours.urls")),
    path('api/diagnostics/', include('diagnostics.urls')),
    # path('api/actes/', include('actes.urls')),

    # Web (CRUD)
    path('referentiels/', include('referentiels.urls_web')),
    path('utilisateurs/', include('utilisateur.urls_web', namespace='utilisateur_web')),
    path('geographie/', include('geographie.urls_web', namespace='geographie_web')),
    path('permissions/', include('permissions.urls_web', namespace='permissions_web')),
    path('antecedents/', include('antecedents.urls_web', namespace='antecedents_web')),
    path('nutrition/', include('nutrition.urls_web', namespace='nutrition_web')),
    path('obstetrique/', include('obstetrique.urls_web', namespace='obstetrique_web')),
    path('social/', include('social.urls_web', namespace='social_web')),
    path('developpement/', include('developpement.urls_web', namespace='developpement_web')),
    path("observations/", include("observations.urls_web", namespace="observations_web")),
    path("parcours/", include("parcours.urls_web", namespace="parcours_web")),
    path("diagnostics/", include("diagnostics.urls_web", namespace="diagnostics_web")),
    path("actes/", include("actes.urls_web", namespace="actes_web")),
    path('consultations/', include('consultations.urls_web', namespace='consultations_web')),

    path('nutrition/patient/', include('nutrition.urls_patient', namespace='nutrition_patient')),
    path('obstetrique/', include('obstetrique.urls_patient', namespace="obstetrique_patient")),
    path('social/', include('social.urls_patient', namespace="social_patient")),
    path('developpement/', include('developpement.urls_patient', namespace="developpement_patient")),
    path('parcours/', include('parcours.urls_patient', namespace='parcours_patient')),
    path('diagnostics/', include('diagnostics.urls_patient', namespace='diagnostics_patient')),
    path('actes/', include('actes.urls_patient', namespace='actes_patient')),
    path('consutlations/', include('consultations.urls_patient', namespace='consultations_patient')),


    path('patients/', include('patients.urls_web', namespace='patients_web')),

    # Accueil / auth
    path('', include('utilisateur.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)