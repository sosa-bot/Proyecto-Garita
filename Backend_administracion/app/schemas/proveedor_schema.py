"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_administracion/app/schemas/proveedor_schema.py

Descripción:
    Esquemas de validación para proveedores frecuentes y placas.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""

# IMPORTS: librerías y módulos usados por este archivo.
from pydantic import BaseModel, field_validator
from typing import Optional
import re



# CLASE ProveedorCreate: define una estructura de datos, esquema, modelo o componente lógico usado por el sistema.
class ProveedorCreate(BaseModel):
    nombre: str
    empresa: Optional[str] = None
    tipo_servicio: Optional[str] = None
    placa_actual: Optional[str] = None

    @field_validator("nombre")

# FUNCIÓN validar_nombre: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_nombre(cls, value):
        value = value.strip()

        if len(value) < 3:
            raise ValueError("El nombre del proveedor debe tener al menos 3 caracteres")

        if not re.match(r"^[A-Za-zÁÉÍÓÚáéíóúñÑ0-9 .,&\-]+$", value):
            raise ValueError("El nombre contiene caracteres no válidos")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @field_validator("empresa")

# FUNCIÓN validar_empresa: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_empresa(cls, value):
        if value is None:
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
            return value

        value = value.strip()

        if len(value) < 2:
            raise ValueError("La empresa debe tener al menos 2 caracteres")

        if not re.match(r"^[A-Za-zÁÉÍÓÚáéíóúñÑ0-9 .,&\-]+$", value):
            raise ValueError("La empresa contiene caracteres no válidos")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @field_validator("tipo_servicio")

# FUNCIÓN validar_tipo_servicio: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_tipo_servicio(cls, value):
        if value is None:
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
            return value

        value = value.strip()

        if len(value) < 3:
            raise ValueError("El tipo de servicio debe tener al menos 3 caracteres")

        if not re.match(r"^[A-Za-zÁÉÍÓÚáéíóúñÑ0-9 .,&\-]+$", value):
            raise ValueError("El tipo de servicio contiene caracteres no válidos")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @field_validator("placa_actual")

# FUNCIÓN validar_placa: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_placa(cls, value):
        if value is None:
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
            return value

        value = value.strip().upper()

        if len(value) < 3 or len(value) > 20:
            raise ValueError("La placa debe tener entre 3 y 20 caracteres")

        if not re.match(r"^[A-Z0-9\-]+$", value):
            raise ValueError("La placa solo debe contener letras, números o guion")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value



# CLASE ProveedorUpdatePlaca: define una estructura de datos, esquema, modelo o componente lógico usado por el sistema.
class ProveedorUpdatePlaca(BaseModel):
    proveedor_id: int
    nueva_placa: str

    @field_validator("proveedor_id")

# FUNCIÓN validar_proveedor_id: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_proveedor_id(cls, value):
        if value <= 0:
            raise ValueError("El proveedor_id debe ser mayor que 0")
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @field_validator("nueva_placa")

# FUNCIÓN validar_nueva_placa: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_nueva_placa(cls, value):
        value = value.strip().upper()

        if len(value) < 3 or len(value) > 20:
            raise ValueError("La placa debe tener entre 3 y 20 caracteres")

        if not re.match(r"^[A-Z0-9\-]+$", value):
            raise ValueError("La placa solo debe contener letras, números o guion")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value
