#!/usr/bin/env python
"""Django's commands-line utility for administrative tasks."""
import os
import sys
from pathlib import Path

from dotenv import load_dotenv


def main():
    """Run administrative tasks."""
    parent_path = Path(__file__).resolve().parent
    dotenv_path = parent_path.parent.joinpath(".env")
    load_dotenv(dotenv_path=dotenv_path)

    # Debug para ver qué configuración se está cargando
    debug_value = os.environ.get("DJANGO_DEBUG", "True")
    print(f"DJANGO_DEBUG value: {debug_value}")

    if os.environ.get("DJANGO_DEBUG", "True").lower() == "true":
        os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.develop")
        print("Loading DEVELOP settings")
    else:
        os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.production")
        print("Loading PRODUCTION settings")

    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
