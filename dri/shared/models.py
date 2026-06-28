from django.db import models
from simple_history.models import HistoricalRecords


class _CustomHistoricalRecords(HistoricalRecords):

    def get_meta_options(self, model):
        meta_opts = super().get_meta_options(model)
        meta_opts["db_table"] = f"{model._meta.db_table}_historial"
        return meta_opts


class Historical(models.Model):
    """
    Abtract Model class to add a history field. Uses HistoricalRecords from simple-history package to manage model history.
    """

    history = _CustomHistoricalRecords(inherit=True)

    class Meta:
        abstract = True
