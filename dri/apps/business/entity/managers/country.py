from dauto.utils import singleton

from  apps.business.entity.models.country import Country
from  shared.managers import ModelManager



class CountryManager(ModelManager, model=Country):


    def get_by_name(self, name) -> Country | None:
        return self.filter(name=name).first()


