from dauto.utils import singleton

from apps.business.entity.models.province import Municipality, Province
from shared.managers import ModelManager


class ProvinceManager(ModelManager, model=Province):

    def get_by_dpa(self, dpa) -> Province | None:
        return self.filter(dpa=dpa).first()

    def get_by_name(self, name) -> Province | None:
        return self.filter(name=name).first()


@singleton
class MunicipalityManager(ModelManager, model=Municipality):

    def get_by_name(self, name) -> Municipality | None:
        return self.filter(name=name).first()

    def get_by_dpa(self, dpa) -> Municipality | None:
        return self.filter(
            municipality_dpa=dpa[2:],
            province__dpa=dpa[:2],
        ).first()
