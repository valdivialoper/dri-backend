from apps.business.passports.managers import PassportManager
from shared.mixins import UpdateVerboseModelMixin


class PassportTypeUpdateMixin(UpdateVerboseModelMixin):

    pass

class PassportUpdateMixin(UpdateVerboseModelMixin):
    manager = PassportManager()
