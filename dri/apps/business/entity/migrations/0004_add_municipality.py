
import csv
from pathlib import Path

from django.db import migrations


def cargar_datos_municipality(apps, schema_editor):
    Municipality = apps.get_model("entity", "Municipality")
    Province = apps.get_model("entity", "Province")
    csv_file_path = Path(__file__).parent / "data/municipalities.csv"

    try:
        with open(csv_file_path, "r", encoding="utf-8-sig") as csvfile:
            reader = csv.DictReader(csvfile)
            print("Encabezados del CSV:", reader.fieldnames)

            municipalities_to_create = []
            for row in reader:
                province_id = row.get("ID_Provincia")

                # Usar get_or_create en lugar de get
                province, created = Province.objects.get_or_create(id=province_id)

                municipality_data = {
                    "id": row.get("ID"),
                    "dpa": row.get("DPA"),
                    "name": row.get("Nombre"),
                    "province": province,  # Asignar la instancia completa
                }

                municipalities_to_create.append(Municipality(**municipality_data))

            Municipality.objects.bulk_create(municipalities_to_create)

    except Exception as e:
        print(f"Error al procesar el archivo CSV: {str(e)}")


def rollback(apps, schema_editor):
    Municipality = apps.get_model("entity", "Municipality")
    Municipality.objects.all().delete()


class Migration(migrations.Migration):

    dependencies = [
        ("entity", "0003_add_province"),
    ]

    operations = [
        migrations.RunPython(cargar_datos_municipality, rollback),
    ]
