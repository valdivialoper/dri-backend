from dauto.drf.viewsets.mixin import UpdateVerboseModelMixin

from  apps.business.entity.managers.entity import EntityManager
from  shared.mixins import ReadSerializerMixin




class UpdateEntityMixin(
    ReadSerializerMixin,
    UpdateVerboseModelMixin,
):
    #- Se actualiza los datos de una entidad -#
    def perform_update(self, serializer):
        entity_manager = EntityManager
        instance = self.get_object()
        entity_manager.update_entity(instance=instance, **serializer.validated_data)
