from rest_framework import mixins
from apps.business.passports.managers import VisaManager


class VisaRetrieveMixin(mixins.RetrieveModelMixin):
    """
    Mixin para obtener detalle de una visa.
    """
    
    queryset = VisaManager.all()