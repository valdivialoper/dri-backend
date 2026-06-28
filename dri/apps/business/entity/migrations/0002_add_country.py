
import csv
from pathlib import Path

from django.db import migrations


def cargar_datos_country(apps, schema_editor):
    Country = apps.get_model("entity", "Country")
    csv_file_path = Path(__file__).parent / "data/codificador_de_paises.csv"

    try:
        with open(csv_file_path, "r", encoding="utf-8-sig") as csvfile:
            reader = csv.DictReader(csvfile)

            print("Encabezados del CSV:", reader.fieldnames)

            country_to_create = []

            for row in reader:
                country_data = {
                    "code_global": row.get("Cod. Global"),
                    
                    "code_region": row.get("Cod. Región"),
                    "name_region": row.get("Nombre Region"),
                    
                    "code_subregion": row.get("Cod. Sub-region"),
                    "name_subregion": row.get("Nombre Sub-region"),
                    
                    "code_intermediate_region": row.get("Cod. Región intermedia"),
                    "name_intermediate_region": row.get("Nombre Region  Intermedia"),

                    "country_or_area": row.get("País o Area"),
                    
                    "code_M49": row.get("Código M49"),
                    "code_ISO_alpha3": row.get("Código ISO-alpha3"),

                }

                country_to_create.append(Country(**country_data))
            Country.objects.bulk_create(country_to_create)

    except Exception as e:
        print(f"Error al procesar el archivo CSV: {str(e)}")


def rollback(apps, schema_editor):
    Contry = apps.get_model("entity", "Country")
    Contry.objects.all().delete()


class Migration(migrations.Migration):

    dependencies = [
        ('entity', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(cargar_datos_country, rollback),
    ]
