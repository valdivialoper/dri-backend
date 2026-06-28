
import csv
from pathlib import Path

from django.db import migrations


def cargar_datos_province(apps, schema_editor):
    Province = apps.get_model("entity", "Province")
    csv_file_path = Path(__file__).parent / "data/provinces.csv"

    try:
        with open(csv_file_path, "r", encoding="utf-8-sig") as csvfile:
            reader = csv.DictReader(csvfile)

            print("Encabezados del CSV:", reader.fieldnames)

            provinces_to_create = []

            for row in reader:
                province_data = {
                    "id": row.get("ID"),
                    "dpa": row.get("DPA"),
                    "name": row.get("Nombre"),
                    "codename": row.get("Cod. Nombre"),
                }

                provinces_to_create.append(Province(**province_data))
            Province.objects.bulk_create(provinces_to_create)

    except Exception as e:
        print(f"Error al procesar el archivo CSV: {str(e)}")


def rollback(apps, schema_editor):
    Province = apps.get_model("entity", "Province")
    Province.objects.all().delete()


class Migration(migrations.Migration):

    dependencies = [
        ("entity", "0002_add_country"),
    ]

    operations = [
        migrations.RunPython(cargar_datos_province, rollback),
    ]
