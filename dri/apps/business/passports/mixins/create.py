from apps.business.passports.managers import PassportManager
from shared.mixins import CreateVerboseModelMixin

class PassportTypeCreateMixin(CreateVerboseModelMixin):

    pass

class PassportCreateMixin(CreateVerboseModelMixin):
    """
    Mixin para crear pasaportes.
    """
    manager = PassportManager()
