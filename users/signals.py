"""
=================================================================
                    users/signals.py
          User yaratilganda avtomatik Profile yaratish
=================================================================
"""

from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import User, Profile


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """
    User yaratilganda avtomatik Profile yaratadi
    
    Args:
        sender: User modeli
        instance: Yaratilgan user obyekti
        created: Yangi yaratildimi? (True/False)
    """
    if created:
        # Yangi user yaratilgan bo'lsa, unga profile yaratamiz
        Profile.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """
    User save bo'lganda Profile ham save bo'ladi
    
    Args:
        sender: User modeli
        instance: User obyekti
    """
    # Agar profile mavjud bo'lmasa, yaratamiz
    if not hasattr(instance, 'profile'):
        Profile.objects.create(user=instance)
    else:
        # Agar mavjud bo'lsa, save qilamiz
        instance.profile.save()