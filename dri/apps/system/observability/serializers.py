from django.utils.translation import gettext as _
from drf_spectacular.utils import extend_schema_field
from easyaudit import models
from rest_framework import serializers

from apps.business.account.serializers.user import UserSerializer


class LogsLoginEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.LoginEvent
        fields = "__all__"


class LogsCRUDEventSerializer(serializers.ModelSerializer):
    # Definir las constantes de tipo
    CREATE = 1
    UPDATE = 2
    DELETE = 3
    M2M_CHANGE = 4
    M2M_CHANGE_REV = 5
    M2M_ADD = 6
    M2M_ADD_REV = 7
    M2M_REMOVE = 8
    M2M_REMOVE_REV = 9
    M2M_CLEAR = 10
    M2M_CLEAR_REV = 11

    # Definir el diccionario de traducciones
    TRANSLATIONS = {
        CREATE: _("Crear"),
        UPDATE: _("Actualizar"),
        DELETE: _("Eliminar"),
        M2M_CHANGE: _("Cambio de Muchos a Muchos"),
        M2M_CHANGE_REV: _("Cambio Inverso de Muchos a Muchos"),
        M2M_ADD: _("Agregar de Muchos a Muchos"),
        M2M_ADD_REV: _("Agregar Inverso de Muchos a Muchos"),
        M2M_REMOVE: _("Eliminar de Muchos a Muchos"),
        M2M_REMOVE_REV: _("Eliminar Inverso de Muchos a Muchos"),
        M2M_CLEAR: _("Limpiar de Muchos a Muchos"),
        M2M_CLEAR_REV: _("Limpiar Inverso de Muchos a Muchos"),
    }

    event_name = serializers.SerializerMethodField()
    content_type = serializers.SlugRelatedField(slug_field="model", read_only=True)
    user = UserSerializer(read_only=True)

    @extend_schema_field(str)
    def get_event_name(self, obj):
        return self.TRANSLATIONS.get(obj.event_type, _("Tipo de evento desconocido"))

    class Meta:
        model = models.CRUDEvent
        exclude = ["user_pk_as_string", "object_id", "event_type"]


class LogsRequestEventSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = models.RequestEvent
        fields = "__all__"
