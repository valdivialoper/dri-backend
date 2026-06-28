from uuid import uuid4
from django.db import models

class MissionRequest(models.Model):
    
    solicitud_mision_id = models.UUIDField(
        primary_key=True, 
        default=uuid4, 
        editable=False,
        db_column='id'  # En la BD se llama 'id'
    )
    
    class Meta:
        db_table = "solicitud_mision"
        verbose_name = "Solicitud de Mision"
        verbose_name_plural = "Solicitudes de Mision"
    
    def __str__(self):
        return str(self.solicitud_mision_id)