from django.db import models


class Country(models.Model):
    """
    País.
    """

    code_global = models.TextField(db_column="codigo_global")

    code_region = models.TextField(db_column="codigo_region")
    name_region = models.TextField(db_column="nombre_region")

    code_subregion = models.TextField(db_column="codigo_subregion")
    name_subregion = models.TextField(db_column="nombre_subregion")

    code_intermediate_region = models.TextField(db_column="codigo_intermediate_region")
    name_intermediate_region = models.TextField(db_column="nombre_intermediate_region")

    country_or_area = models.TextField(db_column="pais_o_area", unique=True)

    code_M49 = models.TextField(db_column="cod_M49")
    code_ISO_alpha3 = models.TextField(db_column="cod_ISO_alpha3")

    def __str__(self):
        return f"{self.country_or_area}"

    class Meta:
        db_table = "pais"
        verbose_name = "Pais"
        verbose_name_plural = "Pais"
