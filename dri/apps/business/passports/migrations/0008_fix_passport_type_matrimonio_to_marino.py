from django.db import migrations, transaction


def forwards(apps, schema_editor):
    PassportType = apps.get_model("passports", "PassportType")
    Passport = apps.get_model("passports", "Passport")
    PassportRequest = apps.get_model("passports", "PassportRequest")
    HistoricalPassport = apps.get_model("passports", "HistoricalPassport")
    HistoricalPassportRequest = apps.get_model("passports", "HistoricalPassportRequest")

    with transaction.atomic():
        matrimonio_qs = PassportType.objects.filter(name="Matrimonio")
        marino = PassportType.objects.filter(name="Marino").first()

        # Caso D: ninguno existe
        if not matrimonio_qs.exists() and marino is None:
            PassportType.objects.create(name="Marino")
            return

        # Caso C: ya está correcto
        if not matrimonio_qs.exists() and marino is not None:
            return

        # Si hay varios "Matrimonio", tomamos uno base
        matrimonio_base = matrimonio_qs.first()

        # Caso A: solo existe Matrimonio
        if marino is None:
            matrimonio_qs.update(name="Marino")
            return

        # Caso B: existen ambos -> mover referencias y borrar Matrimonio
        ids_matrimonio = list(matrimonio_qs.values_list("id", flat=True))

        Passport.objects.filter(passport_type_id__in=ids_matrimonio).update(passport_type_id=marino.id)
        PassportRequest.objects.filter(passport_type_id__in=ids_matrimonio).update(passport_type_id=marino.id)
        HistoricalPassport.objects.filter(passport_type_id__in=ids_matrimonio).update(passport_type_id=marino.id)
        HistoricalPassportRequest.objects.filter(passport_type_id__in=ids_matrimonio).update(passport_type_id=marino.id)

        PassportType.objects.filter(id__in=ids_matrimonio).delete()


def backwards(apps, schema_editor):
    PassportType = apps.get_model("passports", "PassportType")
    # rollback simple: si existe Marino, lo deja como Matrimonio
    # (si tienes ambos en rollback, no forzamos merges inversos para no arriesgar datos)
    PassportType.objects.filter(name="Marino").update(name="Matrimonio")


class Migration(migrations.Migration):
    dependencies = [
        ("passports", "0007_passporttype_description"),
    ]

    operations = [
        migrations.RunPython(forwards, backwards),
    ]