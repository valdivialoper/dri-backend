from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    def handle(self, *args, **options):
        User = get_user_model()
        if not User.objects.filter(username="dri").exists():
            User.objects.create_superuser(
                username="dri", email="dri@gmail.com", password="dri2025"
            )
            self.stdout.write("Superuser creado exitosamente")
