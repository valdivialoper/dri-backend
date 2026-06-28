from rest_framework import mixins, status
from rest_framework.response import Response

from apps.business.passports.managers import VisaManager
from shared.mixins import CreateVerboseModelMixin


class VisaCreateMixin(CreateVerboseModelMixin):
    """
    Mixin para crear visas con mensajes verbosos.
    """
    pass


class VisaCreateMixinWithManager(mixins.CreateModelMixin):
    """
    Mixin para crear visas usando el manager.
    """
    
    manager = VisaManager
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        instance = self.manager.create(serializer.validated_data)
        
        # Retornar el serializer de detalle
        retrieve_serializer = self.get_serializer(instance)
        return Response(retrieve_serializer.data, status=status.HTTP_201_CREATED)