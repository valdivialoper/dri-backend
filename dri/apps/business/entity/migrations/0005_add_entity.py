import csv
from pathlib import Path
from django.db import migrations


def cargar_datos_entity(apps, schema_editor):
    Entity = apps.get_model("entity", "Entity")
    Country = apps.get_model("entity", "Country")
    Municipality = apps.get_model("entity", "Municipality")
    csv_file_path = Path(__file__).parent / "data/entidades.csv"

    municipalities = {m.dpa: m for m in Municipality.objects.all()}
    provinces = {m: m.province for m in Municipality.objects.all()}

    try:
        with open(csv_file_path, "r", encoding="utf-8-sig") as csvfile:
            reader = csv.DictReader(csvfile)

            print("Encabezados del CSV:", reader.fieldnames)
            country = Country.objects.get(id=70)
            entities_to_create = []

            for row in reader:
                municipality = municipalities.get(row.get("DPA"), None)
                province = provinces.get(municipality, None)
                entity_data = {
                    "code": row.get("CODIGO"),
                    "name": row.get("DESC"),
                    "short_name": row.get("CORTA"),
                    "abbreviated_name": row.get("SIGLAS"),
                    "legal_domicile": row.get("DIREC"),
                    "dpa": row.get("DPA"),
                    "type": "NATIONAL_COMPANY",
                    "country": country,
                    "province": province,
                    "municipality": municipality,
                    "nae": row.get("NAE"),
                    "nae_description": row.get("DESCRIPCION NAE"),
                    "cnae": row.get("cnae"),
                    "cnae_description": row.get("DESCRIPCION CNAE"),
                    "forg": row.get("FORG"),
                    "forg_description": row.get("DESFO"),
                }

                entities_to_create.append(Entity(**entity_data))
            Entity.objects.bulk_create(entities_to_create)

    except Exception as e:
        print(f"Error al procesar el archivo CSV: {str(e)}")


def rollback(apps, schema_editor):
    Entity = apps.get_model("entity", "Entity")
    Entity.objects.all().delete()


class Migration(migrations.Migration):

    dependencies = [
        ("entity", "0004_add_municipality"),
    ]

    operations = [
        migrations.RunPython(cargar_datos_entity, rollback),
    ]
