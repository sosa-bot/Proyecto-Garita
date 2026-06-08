"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_administracion/app/schemas/vivienda_schema.py

Descripción:
    Esquemas de validación para viviendas: dirección, descripción, estado y número de casa.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""

# IMPORTS: librerías y módulos usados por este archivo.
from pydantic import BaseModel, field_validator
from typing import Optional
import re



# CLASE ViviendaCreate: define una estructura de datos, esquema, modelo o componente lógico usado por el sistema.
class ViviendaCreate(BaseModel):
    direccion: str
    descripcion: Optional[str] = None

    @field_validator("direccion")

# FUNCIÓN validar_direccion: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_direccion(cls, value):
        value = value.strip()

        if len(value) < 3:
            raise ValueError("La dirección debe tener al menos 3 caracteres")

        if not re.match(r"^[A-Za-zÁÉÍÓÚáéíóúñÑ0-9 #.,\-]+$", value):
            raise ValueError("La dirección contiene caracteres no válidos")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @field_validator("descripcion")

# FUNCIÓN validar_descripcion: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_descripcion(cls, value):
        if value is None:
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
            return value

        value = value.strip()

        if len(value) > 300:
            raise ValueError("La descripción no debe superar los 300 caracteres")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value



# CLASE ViviendaResponse: define una estructura de datos, esquema, modelo o componente lógico usado por el sistema.
class ViviendaResponse(BaseModel):
    id: int
    numero_casa: int
    direccion: str
    descripcion: Optional[str] = None
    estado: str


# CLASE Config: define una estructura de datos, esquema, modelo o componente lógico usado por el sistema.
    class Config:
        from_attributes = True


# CLASE ViviendaUpdate: define una estructura de datos, esquema, modelo o componente lógico usado por el sistema.
class ViviendaUpdate(BaseModel):
    direccion: str
    descripcion: Optional[str] = None
    estado: str = "OCUPADA"

    @field_validator("direccion")

# FUNCIÓN validar_direccion_update: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_direccion_update(cls, value):
        value = value.strip()
        if len(value) < 3:
            raise ValueError("La dirección debe tener al menos 3 caracteres")
        if not re.match(r"^[A-Za-zÁÉÍÓÚáéíóúñÑ0-9 #.,\-]+$", value):
            raise ValueError("La dirección contiene caracteres no válidos")
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @field_validator("descripcion")

# FUNCIÓN validar_descripcion_update: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_descripcion_update(cls, value):
        if value is None:
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
            return value
        value = value.strip()
        if len(value) > 300:
            raise ValueError("La descripción no debe superar los 300 caracteres")
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @field_validator("estado")

# FUNCIÓN validar_estado_update: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_estado_update(cls, value):
        value = value.strip().upper()
        if value not in ["OCUPADA", "DESOCUPADA"]:
            raise ValueError("El estado debe ser OCUPADA o DESOCUPADA")
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value
