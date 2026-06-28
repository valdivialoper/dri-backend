from dauto.drf.viewsets.mixin import UpdateVerboseModelMixin

from apps.business.persons.managers import PersonManager
from shared.mixins import ReadSerializerMixin


class PersonUpdateMixin(ReadSerializerMixin, UpdateVerboseModelMixin):
    def perform_update(self, serializer):
        person_manager = PersonManager()
        person_manager.update_person(serializer.instance, **serializer.validated_data)
