"""
Servicios para Province y Municipality.

Provee métodos para validar existencia y obtener objetos de 
Province y Municipality por ID o código DPA, así como verificar relaciones entre ellos.
"""
from apps.business.entity.managers.province import ProvinceManager, MunicipalityManager
from apps.business.entity.models.province import Province, Municipality


class ProvinceService:
    """
    Servicio para operaciones relacionadas con Province.
    """

    def exists_province(self, id) -> bool:
        """
        Verifica si la provincia existe.

        :param id: ID de la provincia
        :return: bool
        """
        return ProvinceManager().filter(id=id).exists()

    def get_province_object_by_id(self, id: int) -> Province | None:
        """
        Obtiene el objeto Province por ID.

        :param id: ID de la provincia
        :return: Province o None
        """
        return ProvinceManager().filter(id=id).first()

    def get_province_by_dpa(self, dpa: str) -> Province | None:
        """
        Obtiene la provincia por código DPA.

        :param dpa: código DPA de la provincia
        :return: Province o None
        """
        return ProvinceManager().get_by_dpa(dpa)


class MunicipalityService:
    """
    Servicio para operaciones relacionadas con Municipality.
    """

    def exists_municipality(self, id) -> bool:
        """
        Verifica si el municipio existe.

        :param id: ID del municipio
        :return: bool
        """
        return MunicipalityManager().filter(id=id).exists()

    def get_municipality_object_by_id(self, id: int) -> Municipality | None:
        """
        Obtiene el objeto Municipality por ID.

        :param id: ID del municipio
        :return: Municipality o None
        """
        return MunicipalityManager().filter(id=id).first()

    def municipality_belongs_to_province(self, municipality_id: int, province_id: int) -> bool:
        """
        Verifica si el municipio pertenece a la provincia indicada.

        :param municipality_id: ID del municipio
        :param province_id: ID de la provincia
        :return: bool
        """
        return MunicipalityManager().filter(
            id=municipality_id,
            province_id=province_id,
        ).exists()

    def get_municipality_by_dpa(self, dpa: str) -> Municipality | None:
        """
        Obtiene el municipio por código DPA.

        :param dpa: código DPA del municipio (4 dígitos)
        :return: Municipality o None
        """
        return MunicipalityManager().get_by_dpa(dpa)