from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Episode
from .views import register_auto_downloads


@receiver(post_save, sender=Episode)
def handle_episode_create(sender, instance, created, **kwargs):
    if created:
        register_auto_downloads(instance)
