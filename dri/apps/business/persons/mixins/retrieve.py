from rest_framework import status
from rest_framework.response import Response
from rest_framework.viewsets import mixins


class PersonRetrieveMixin(mixins.RetrieveModelMixin):

    def retrieve(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())

        # 🔥 Compatibilidad: lookup_fields o lookup_field
        if hasattr(self, "lookup_fields"):
            lookup = {
                field: self.kwargs.get(field)
                for field in self.lookup_fields
            }
        else:
            lookup_field = getattr(self, "lookup_field", "pk")
            lookup = {lookup_field: self.kwargs.get(lookup_field)}

        try:
            instance = queryset.get(**lookup)
            serializer = self.get_serializer(instance)
            return Response(serializer.data)

        except queryset.model.DoesNotExist:
            return Response(None, status=status.HTTP_404_NOT_FOUND)