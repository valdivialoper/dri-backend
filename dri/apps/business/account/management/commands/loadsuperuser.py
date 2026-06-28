import os
from django.contrib.auth.hashers import make_password
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import IntegrityError


class Command(BaseCommand):
    help = "Create a superuser if not exists"

    def handle(self, *args, **options):
        # Load values from environment variables or use default values
        username = os.getenv("DJANGO_SUPERUSER_USERNAME", "dri")
        password = os.getenv("DJANGO_SUPERUSER_PASSWORD", "dri2025")
        email = os.getenv("DJANGO_SUPERUSER_EMAIL", "dri@gmail.com")
        User = get_user_model()

        try:
            user = User(
                email=email,
                username=username,
                password=make_password(password),
                is_superuser=True,
                is_active=True,
                is_enabled=True,
            )
            self.stdout.write(
                self.style.SUCCESS(f"Superuser {user.username} created successfully!")
            )
        except IntegrityError as e:
            self.stdout.write(self.style.SUCCESS(f"Superuser already exists!"))
