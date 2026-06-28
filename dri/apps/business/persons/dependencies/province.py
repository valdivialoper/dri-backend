"""
Dependencias de Province y Municipality para el módulo Persons.

Define las interfaces (Protocol) que el módulo persons espera de los
servicios de Province y Municipality
"""
import functools
import typing

from dauto.utils import using
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured


class ProvinceService(typing.Protocol):
    """
    Protocolo que define la interfaz esperada del servicio de Province.
    """

    def exists_province(self, id) -> bool:
        """Verifica si la provincia existe."""
        pass

    def get_province_object_by_id(self, id: int):
        """Obtiene el objeto Province por ID."""
        pass

    def get_province_by_dpa(self, dpa: str):
        """Obtiene la provincia por código DPA."""
        pass


class MunicipalityService(typing.Protocol):
    """
    Protocolo que define la interfaz esperada del servicio de Municipality.
    """

    def exists_municipality(self, id) -> bool:
        """Verifica si el municipio existe."""
        pass

    def get_municipality_object_by_id(self, id: int):
        """Obtiene el objeto Municipality por ID."""
        pass

    def municipality_belongs_to_province(self, municipality_id: int, province_id: int) -> bool:
        """Verifica si el municipio pertenece a la provincia."""
        pass

    def get_municipality_by_dpa(self, dpa: str):
        """Obtiene el municipio por código DPA."""
        pass


@functools.cache
def get_province_service() -> ProvinceService:
    """
    Obtiene la instancia del servicio de Province.
    
    Utiliza caché para evitar múltiples instanciaciones.
    La implementación se obtiene de settings.SERVICES["PROVINCE"].
    """
    try:
        return using(settings.SERVICES.get("PROVINCE"))()
    except Exception as e:
        raise ImproperlyConfigured(e)


@functools.cache
def get_municipality_service() -> MunicipalityService:
    """
    Obtiene la instancia del servicio de Municipality.
    
    Utiliza caché para evitar múltiples instanciaciones.
    La implementación se obtiene de settings.SERVICES["MUNICIPALITY"].
    """
    try:
        return using(settings.SERVICES.get("MUNICIPALITY"))()
    except Exception as e:
        raise ImproperlyConfigured(e)