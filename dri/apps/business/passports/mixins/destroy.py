from rest_framework import mixins, status
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser
from apps.business.passports.managers import PassportManager


class PassportDestroyMixin(mixins.DestroyModelMixin):
    """
    Mixin para eliminar pasaportes.
    Solo Admin puede eliminar.
    """
    
    manager = PassportManager()
    permission_classes = [IsAdminUser]
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        # El manager maneja validaciones si es necesario
        self.manager.delete(instance, self.request)
        return Response(status=status.HTTP_204_NO_CONTENT)