import inspect

from django.conf import settings
from django.db import models
from django.db.models import QuerySet
from rest_framework.permissions import BasePermission, SAFE_METHODS, IsAuthenticated


class ByOperationPermissionMixin:
    """
    Determina los permisos según la operación que se realiza en la vista.
    """

    # noinspection PyUnresolvedReferences
    def get_permissions(self):
        old: dict = self.permission_classes

        if getattr(settings, "DEBUG"):
            return []

        if hasattr(self, "action") and self.action in old:
            permission_list = old.get(self.action)
        elif self.request.method in ["GET", "HEAD", "OPTIONS"]:
            permission_list = old.get("read")
        else:
            permission_list = old.get("write")

        if permission_list is None and not getattr(settings, "DEBUG"):
            permission_list = getattr(settings, "REST_FRAMEWORK").get(
                "DEFAULT_PERMISSION_CLASSES", [IsAuthenticated]
            )

        return [permission() for permission in permission_list]


class ReadOnly(BasePermission):
    def has_permission(self, request, view):
        return request.method in SAFE_METHODS


class IsRegisterUser(BasePermission):

    def has_permission(self, request, view):
        return request.user.username == "driregister"


def generate_permission_classes(container):
    """
    Generate UserObjectPermissionBase and GroupObjectPermissionBase subclasses for all models.
    """
    for _, klass in inspect.getmembers(container):
        if inspect.isclass(klass) and issubclass(klass, models.Model):
            generate_permission_class(klass)


def generate_permission_class(model):
    """
    Generate UserObjectPermissionBase and GroupObjectPermissionBase subclasses for a specific model.
    """
    from guardian.models import UserObjectPermissionBase, GroupObjectPermissionBase

    model_name = model.__name__
    app_label = model._meta.app_label

    # Define the class name
    user_permission_class_name = f"{model_name}UserObjectPermission"
    group_permission_class_name = f"{model_name}GroupObjectPermission"

    # Create the UserObjectPermissionBase subclass
    user_permission_class = type(
        user_permission_class_name,
        (UserObjectPermissionBase,),
        {
            "content_object": models.ForeignKey(model, on_delete=models.CASCADE),
            "Meta": type("Meta", (), {"app_label": app_label}),
            "__module__": f"{app_label}.permissions",
        },
    )

    # Create the GroupObjectPermissionBase subclass
    group_permission_class = type(
        group_permission_class_name,
        (GroupObjectPermissionBase,),
        {
            "content_object": models.ForeignKey(model, on_delete=models.CASCADE),
            "Meta": type("Meta", (), {"app_label": app_label}),
            "__module__": f"{app_label}.permissions",
        },
    )

    # Register the classes with Django
    globals()[user_permission_class_name] = user_permission_class
    globals()[group_permission_class_name] = group_permission_class
