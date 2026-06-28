from apps.business.passports.managers import PassportRequestManager
from shared.mixins import UpdateVerboseModelMixin


class PassportRequestUpdateMixin(UpdateVerboseModelMixin):
    """
    Mixin para actualizar solicitudes de pasaporte.
    Solo permite PATCH (actualización parcial).
    El manager se encarga de las validaciones de negocio
    (no se puede cambiar la persona, etc.).
    """

    manager = PassportRequestManager
