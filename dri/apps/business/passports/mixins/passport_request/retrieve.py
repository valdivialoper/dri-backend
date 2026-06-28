from rest_framework import mixins
from apps.business.passports.managers import PassportRequestManager


class PassportRequestRetrieveMixin(mixins.RetrieveModelMixin):
    """
    Mixin para obtener detalles de un pasaporte.
    """
    
    queryset = PassportRequestManager