from django.apps import AppConfig


class AntecedentsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'antecedents'
    verbose_name = 'Antécédents médicaux'

    def ready(self):
        # Décoration dynamique de PatientAdmin — NON intrusive pour le socle.
        from . import admin_inlines  # noqa: F401