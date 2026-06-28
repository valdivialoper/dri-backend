from apps.business.passports.managers import VisaManager
from shared.mixins import UpdateVerboseModelMixin


class VisaUpdateMixin(UpdateVerboseModelMixin):
    """
    Mixin para actualizar visas.
    Solo permite PATCH (actualización parcial).
    El manager se encarga de las validaciones de negocio
    (no se puede cambiar el titular o pasaporte, etc.).
    """

    manager = VisaManager
