"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_Garita/app/schemas/placa_schema.py

Descripción:
    Esquemas para búsqueda de placas.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""

# IMPORTS: librerías y módulos usados por este archivo.
from pydantic import BaseModel, field_validator
import re



# CLASE PlacaBuscarRequest: define una estructura de datos, esquema, modelo o componente lógico usado por el sistema.
class PlacaBuscarRequest(BaseModel):
    placa: str

    @field_validator("placa")

# FUNCIÓN validar_placa: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_placa(cls, value):
        value = value.strip().upper()

        if len(value) < 3 or len(value) > 20:
            raise ValueError("La placa debe tener entre 3 y 20 caracteres")

        if not re.match(r"^[A-Z0-9\-]+$", value):
            raise ValueError("La placa solo debe contener letras, números o guion")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value
