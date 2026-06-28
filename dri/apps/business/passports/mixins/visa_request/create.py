from apps.business.passports.managers import VisaRequestManager
from shared.mixins import CreateVerboseModelMixin


class VisaRequestCreateMixin(CreateVerboseModelMixin):
    """
    Mixin para crear solicitudes de visa.
    """

    manager = VisaRequestManager
