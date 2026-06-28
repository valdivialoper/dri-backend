from apps.business.passports.managers import PassportRequestManager
from shared.mixins import CreateVerboseModelMixin

class PassportRequestCreateMixin(CreateVerboseModelMixin):
    """
    Mixin para crear solicitudes de pasaporte usando el manager personalizado.
    """

    manager = PassportRequestManager
