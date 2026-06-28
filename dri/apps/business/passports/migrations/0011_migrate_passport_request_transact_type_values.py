from django.db import migrations


def forwards(apps, schema_editor):
    PassportRequest = apps.get_model("passports", "PassportRequest")
    HistoricalPassportRequest = apps.get_model("passports", "HistoricalPassportRequest")

    # Valores legacy -> valores nuevos
    mapping = {
        "MAKING": "CONFECCION",
        "EXTENSION": "PRORROGA",
    }

    for old_value, new_value in mapping.items():
        PassportRequest.objects.filter(transact_type=old_value).update(transact_type=new_value)
        HistoricalPassportRequest.objects.filter(transact_type=old_value).update(transact_type=new_value)


def backwards(apps, schema_editor):
    PassportRequest = apps.get_model("passports", "PassportRequest")
    HistoricalPassportRequest = apps.get_model("passports", "HistoricalPassportRequest")

    # Reversa a valores anteriores
    reverse_mapping = {
        "CONFECCION": "MAKING",
        "PRORROGA": "EXTENSION",
    }

    for old_value, new_value in reverse_mapping.items():
        PassportRequest.objects.filter(transact_type=old_value).update(transact_type=new_value)
        HistoricalPassportRequest.objects.filter(transact_type=old_value).update(transact_type=new_value)


class Migration(migrations.Migration):

    dependencies = [
        ("passports", "0010_alter_historicalpassportrequest_transact_type_and_more"),
    ]

    operations = [
        migrations.RunPython(forwards, backwards),
    ]