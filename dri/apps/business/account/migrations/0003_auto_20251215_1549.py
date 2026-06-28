from django.db import migrations
from django.contrib.auth import get_user_model
import os


def create_superuser(apps, schema_editor):
    User = get_user_model()

    # Datos del superusuario
    username = "dri"
    email = "dri@gmail.com"
    password = "dri@gmail.com"  # Cambia esto por una contraseña más segura

    if not User.objects.filter(username=username).exists():
        print(f"Creando superusuario: {username}")

        # Crear el usuario usando create_user (método base)
        user = User.objects.create_superuser(
            email=email, username=username, password=password
        )

        print(f"Superusuario {username} creado exitosamente")
    else:
        print(f"El usuario {username} ya existe")


def delete_superuser(apps, schema_editor):
    User = get_user_model()
    username = "dri"

    try:
        user = User.objects.get(username=username)
        user.delete()
        print(f"Superusuario {username} eliminado")
    except User.DoesNotExist:
        print(f"El usuario {username} no existe")


class Migration(migrations.Migration):

    dependencies = [
        ("account", "0002_alter_userrole_role"),  # Cambia esto por tu última migración
    ]

    operations = [
        migrations.RunPython(create_superuser, delete_superuser),
    ]
