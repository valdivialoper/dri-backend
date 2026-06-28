from django.db import IntegrityError
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
import re

def custom_exception_handler(exc, context):
    # Primero, obtener la respuesta por defecto de DRF
    response = exception_handler(exc, context)
    
    # Si es un IntegrityError de Django (error de base de datos)
    if isinstance(exc, IntegrityError):
        error_message = str(exc)
        
        # Detectar el error de constraint única
        if 'unique_project_person' in error_message:
            return Response(
                {
                    "error": "owner_already_exists",
                    "message": "La persona que se desea designar como propietario ya posee una participación en el proyecto",
                },
                status=status.HTTP_409_CONFLICT  
            )
        
        # Detectar otros errores de constraint única
        # elif 'llave duplicada' in error_message.lower() or 'duplicate key' in error_message.lower():
        #     return Response(
        #         {
        #             "error": "duplicate_entry",
        #             "message": "Registro duplicado viola restricción de unicidad",
        #             "details": {"error_message": error_message}
        #         },
        #         status=status.HTTP_409_CONFLICT  
        #     )
    
        elif 'unique_project_entity' in error_message:
            return Response(
                {
                    "error": "entity_already_exists",
                    "message": "La entidad que se desea designar como propietario ya posee una participación en el proyecto",
                },
                status=status.HTTP_409_CONFLICT  
            )
    # Para otros tipos de errores, usar la respuesta por defecto
    return response