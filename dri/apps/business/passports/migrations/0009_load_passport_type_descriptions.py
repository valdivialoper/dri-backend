import csv
from pathlib import Path
from django.db import migrations


def load_passport_type_descriptions(apps, schema_editor):
    PassportType = apps.get_model("passports", "PassportType")
    csv_file_path = Path(__file__).parent / "data/tipos_pasaporte_descripcion.csv"

    with open(csv_file_path, "r", encoding="utf-8-sig") as csvfile:
        reader = csv.DictReader(csvfile)

        required_columns = {"Nombre", "Descripcion"}
        if not reader.fieldnames or not required_columns.issubset(set(reader.fieldnames)):
            raise ValueError("El CSV debe tener columnas 'Nombre' y 'Descripcion'")

        for row in reader:
            name = (row.get("Nombre") or "").strip()
            description = (row.get("Descripcion") or "").strip()

            if not name:
                continue

            obj = PassportType.objects.filter(name__iexact=name).first()
            if obj:
                obj.description = description or None
                obj.save(update_fields=["description"])
            else:
                PassportType.objects.create(
                    name=name,
                    description=description or None,
                )


def rollback_passport_type_descriptions(apps, schema_editor):
    PassportType = apps.get_model("passports", "PassportType")
    csv_file_path = Path(__file__).parent / "data/tipos_pasaporte_descripcion.csv"

    try:
        with open(csv_file_path, "r", encoding="utf-8-sig") as csvfile:
            reader = csv.DictReader(csvfile)
            names = [(row.get("Nombre") or "").strip() for row in reader]
            names = [name for name in names if name]

        if names:
            PassportType.objects.filter(name__in=names).update(description=None)
    except FileNotFoundError:
        pass


class Migration(migrations.Migration):
    atomic = True

    dependencies = [
        ("passports", "0008_fix_passport_type_matrimonio_to_marino"),
    ]

    operations = [
        migrations.RunPython(
            load_passport_type_descriptions,
            rollback_passport_type_descriptions,
        ),
    ]