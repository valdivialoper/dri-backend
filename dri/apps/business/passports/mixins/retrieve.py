from rest_framework import mixins
from apps.business.passports.managers import PassportManager


class PassportRetrieveMixin(mixins.RetrieveModelMixin):
    """
    Mixin para obtener detalles de un pasaporte.
    """
    
    queryset = PassportManager().all()