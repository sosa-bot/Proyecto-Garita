"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_Garita/app/schemas/salida_schema.py

Descripción:
    Esquemas para registrar salida de visitas.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""

# IMPORTS: librerías y módulos usados por este archivo.
from pydantic import BaseModel, field_validator



# CLASE SalidaCreate: define una estructura de datos, esquema, modelo o componente lógico usado por el sistema.
class SalidaCreate(BaseModel):
    visita_id: int

    @field_validator("visita_id")

# FUNCIÓN validar_visita_id: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_visita_id(cls, value):
        if value <= 0:
            raise ValueError("El visita_id debe ser mayor que 0")
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value
