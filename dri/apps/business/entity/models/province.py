from django.db import models


class Province(models.Model):
    """
    Provincia de país.
    """

    dpa = models.CharField(db_column="dpa", unique=True)
    name = models.TextField(db_column="nombre", unique=True)
    codename = models.TextField(null=True, db_column="codename")

    def __str__(self):
        return f"{self.name}"

    class Meta:
        db_table = "provinces"
        verbose_name = "Province"
        verbose_name_plural = "Provinces"


class Municipality(models.Model):
    """
    Municipio del país.
    """

    province = models.ForeignKey(
        Province,
        on_delete=models.CASCADE,
        db_column="provincia",
        related_name="municipalities",
    )
    name = models.TextField(db_column="nombre")
    dpa = models.CharField(db_column="dpa")

    def __str__(self):
        return f"{self.name} f[{self.province.name}]"

    class Meta:
        db_table = "municipios"
        verbose_name = "Municipality"
        verbose_name_plural = "Municipalities"


__all__ = ["Province", "Municipality"]
