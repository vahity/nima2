from django.apps import AppConfig


class MediaPortalConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'media_portal'
    verbose_name = 'پرتال ویدیو'

    def ready(self):
        from . import signals  # noqa: F401
