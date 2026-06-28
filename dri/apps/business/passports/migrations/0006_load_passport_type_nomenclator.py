import csv
from pathlib import Path
from django.db import migrations

def load_passport_types(apps, schema_editor):
    PassportType = apps.get_model("passports", "PassportType")  # nombre de la app: "passports"
    csv_file_path = Path(__file__).parent / "data/tipos_pasaporte.csv"

    try:
        with open(csv_file_path, "r", encoding="utf-8-sig") as csvfile:
            reader = csv.DictReader(csvfile)
            print("Encabezados del CSV:", reader.fieldnames)
            # Validar que existe columna 'Nombre'
            if 'Nombre' not in reader.fieldnames:
                raise ValueError("El CSV debe tener una columna 'Nombre'")
            
            types_to_create = []
            for row in reader:
                name = row.get("Nombre", "").strip()
                if name:
                    # Opcional: si hay columna 'id' se podría usar, pero por ahora solo nombre
                    # Evitar duplicados en el mismo batch
                    if not PassportType.objects.filter(name=name).exists():
                        types_to_create.append(PassportType(name=name))
                    else:
                        print(f"Tipo {name} ya existe, se omite.")
            
            print(f"Tipos de pasaporte nuevos a crear: {len(types_to_create)}")
            if types_to_create:
                PassportType.objects.bulk_create(types_to_create)
                print(f"Creados {len(types_to_create)} tipos de pasaporte")
            else:
                print("No hay nuevos tipos para crear")
                
    except FileNotFoundError:
        print(f"Archivo no encontrado: {csv_file_path}")
    except Exception as e:
        print(f"Error al procesar el CSV: {str(e)}")
        raise

def rollback_passport_types(apps, schema_editor):
    PassportType = apps.get_model("passports", "PassportType")
    # Eliminar los tipos que hayamos creado en esta migración, pero cuidado si ya existían.
    # Como solo creamos los que no existían antes, podemos eliminarlos por nombre si fueron añadidos ahora.
    # Una opción más segura: leer el CSV de nuevo y borrar solo esos nombres.
    csv_file_path = Path(__file__).parent / "data/tipos_pasaporte.csv"
    try:
        with open(csv_file_path, "r", encoding="utf-8-sig") as csvfile:
            reader = csv.DictReader(csvfile)
            names_to_delete = [row.get("Nombre", "").strip() for row in reader if row.get("Nombre", "").strip()]
        if names_to_delete:
            deleted_count = PassportType.objects.filter(name__in=names_to_delete).delete()[0]
            print(f"Eliminados {deleted_count} tipos de pasaporte durante rollback")
        else:
            print("No se eliminaron tipos (lista vacía)")
    except FileNotFoundError:
        print("Archivo CSV no encontrado para rollback, no se eliminaron tipos.")
    except Exception as e:
        print(f"Error durante rollback: {e}")
        # No raise para no interrumpir rollback

class Migration(migrations.Migration):
    atomic = True
    dependencies = [
        ('passports', '0005_passporttype_remove_historicalpassport_entity_and_more'),  # reemplazar con la migración anterior real
    ]
    operations = [
        migrations.RunPython(load_passport_types, rollback_passport_types),
    ]