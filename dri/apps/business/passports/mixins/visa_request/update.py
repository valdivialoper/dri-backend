from apps.business.passports.managers import VisaRequestManager
from shared.mixins import UpdateVerboseModelMixin


class VisaRequestUpdateMixin(UpdateVerboseModelMixin):
    """
    Mixin para actualizar solicitudes de visa.
    Solo permite PATCH (actualización parcial).
    El manager se encarga de las validaciones de negocio
    (no se puede cambiar la persona o pasaporte, etc.).
    """

    manager = VisaRequestManager
