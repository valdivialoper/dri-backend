"""
Mixin para eliminar personas.
"""
from shared.mixins import CustomDestroyModelMixin


class PersonDestroyMixin(CustomDestroyModelMixin):
    """
    Mixin que provee la funcionalidad de eliminación para Person.
    
    Hereda de DestroyModelMixin de DRF que implementa la acción destroy
    para eliminar una instancia del modelo.
    """
    pass