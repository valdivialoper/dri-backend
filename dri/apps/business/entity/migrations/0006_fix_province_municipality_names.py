"""
Migración para corregir nombres de provincias y municipios según
el Codificador de la División Político Administrativa (CoDPA)
de la Oficina Nacional de Estadísticas (ONE) de Cuba.

Correcciones:
- Provincias: Intercambio de nombres Holguín/Granma (DPA 32/33)
- Municipios: Corrección de acentos y nombres completos
"""
from django.db import migrations


def fix_names(apps, schema_editor):
    """
    Corrige los nombres de provincias y municipios según la ONE.
    
    Nota: El campo 'name' de Province tiene constraint UNIQUE,
    por lo que el intercambio debe hacerse en 3 pasos usando
    un nombre temporal.
    """
    Province = apps.get_model('entity', 'Province')
    Municipality = apps.get_model('entity', 'Municipality')
    
    # === PROVINCIAS ===
    # Intercambio usando nombre temporal para evitar violación de UNIQUE
    # Paso 1: DPA 33 (Holguín) -> nombre temporal
    Province.objects.filter(dpa='33').update(name='__TEMP_GRANMA__', codename='GR')
    # Paso 2: DPA 32 (Granma) -> Holguín
    Province.objects.filter(dpa='32').update(name='Holguín', codename='HG')
    # Paso 3: DPA 33 (temporal) -> Granma
    Province.objects.filter(dpa='33').update(name='Granma')
    
    # === MUNICIPIOS ===
    # Correcciones de acentos y nombres
    municipality_corrections = [
        ('2208', 'Alquízar'),        # Alquizar -> Alquízar
        ('2211', 'San Cristóbal'),   # San Cristobal -> San Cristóbal
        ('3001', 'Carlos Manuel de Céspedes'),  # Carlos M. de Céspedes -> nombre completo
        ('3204', 'Antilla'),         # Antillas -> Antilla (singular)
        ('3311', 'Bartolomé Masó'),  # Bartolome -> Bartolomé (acento)
        ('3506', 'Imías'),           # Imias -> Imías (acento)
    ]
    
    for dpa, correct_name in municipality_corrections:
        Municipality.objects.filter(dpa=dpa).update(name=correct_name)


def reverse_fix_names(apps, schema_editor):
    """
    Reversa las correcciones (vuelve al estado anterior).
    """
    Province = apps.get_model('entity', 'Province')
    Municipality = apps.get_model('entity', 'Municipality')
    
    # === PROVINCIAS (reversa con nombre temporal) ===
    # Paso 1: DPA 32 (Holguín) -> nombre temporal
    Province.objects.filter(dpa='32').update(name='__TEMP_HOLGUIN__', codename='GR')
    # Paso 2: DPA 33 (Granma) -> Holguín
    Province.objects.filter(dpa='33').update(name='Holguín', codename='HG')
    # Paso 3: DPA 32 (temporal) -> Granma
    Province.objects.filter(dpa='32').update(name='Granma')
    
    # === MUNICIPIOS (reversa) ===
    municipality_reversals = [
        ('2208', 'Alquizar'),
        ('2211', 'San Cristobal'),
        ('3001', 'Carlos M. de Céspedes'),
        ('3204', 'Antillas'),
        ('3311', 'Bartolome Masó'),
        ('3506', 'Imias'),
    ]
    
    for dpa, original_name in municipality_reversals:
        Municipality.objects.filter(dpa=dpa).update(name=original_name)


class Migration(migrations.Migration):

    dependencies = [
        ('entity', '0005_add_entity'),
    ]

    operations = [
        migrations.RunPython(fix_names, reverse_fix_names),
    ]