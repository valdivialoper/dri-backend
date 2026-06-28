from apps.business.account import models
from django.db.models.signals import post_delete
from django.dispatch import receiver


@receiver(signal=post_delete, sender=models.UserRole)
def on_user_role_deleted(sender, instance, **kwargs):
    user_roles = instance.user.roles_entities.all()
    if len(user_roles) == 0:
        instance.user.is_enabled = False
        instance.user.save()
