"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_Garita/app/schemas/proveedor_schema.py

Descripción:
    Esquemas para movimientos de proveedores.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""

# IMPORTS: librerías y módulos usados por este archivo.
from pydantic import BaseModel, field_validator
from typing import Optional
import re



# CLASE EntradaProveedorCreate: define una estructura de datos, esquema, modelo o componente lógico usado por el sistema.
class EntradaProveedorCreate(BaseModel):
    codigo_unico: str
    vivienda_id: Optional[int] = None
    placa: Optional[str] = None

    empresa: Optional[str] = None
    motivo: Optional[str] = None

    observacion: Optional[str] = None

    @field_validator("codigo_unico")

# FUNCIÓN validar_codigo_unico: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_codigo_unico(cls, value):
        value = value.strip().upper()

        if len(value) < 5:
            raise ValueError("El código único del proveedor no es válido")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @field_validator("vivienda_id")

# FUNCIÓN validar_vivienda_id: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_vivienda_id(cls, value):
        if value is None:
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
            return value

        if value <= 0:
            raise ValueError("El vivienda_id debe ser mayor que 0")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @field_validator("placa")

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
    
    @field_validator("empresa")

# FUNCIÓN validar_empresa: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_empresa(cls, value):
        if value is None:
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
            return value

        value = value.strip()

        if len(value) > 100:
            raise ValueError("La empresa no debe superar los 100 caracteres")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value


    @field_validator("motivo")

# FUNCIÓN validar_motivo: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_motivo(cls, value):
        if value is None:
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
            return value

        value = value.strip()

        if len(value) > 100:
            raise ValueError("El motivo no debe superar los 100 caracteres")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @field_validator("observacion")

# FUNCIÓN validar_observacion: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_observacion(cls, value):
        if value is None:
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
            return value

        value = value.strip()

        if len(value) > 300:
            raise ValueError("La observación no debe superar los 300 caracteres")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value



# CLASE SalidaProveedorCreate: define una estructura de datos, esquema, modelo o componente lógico usado por el sistema.
class SalidaProveedorCreate(BaseModel):
    movimiento_id: int

    @field_validator("movimiento_id")

# FUNCIÓN validar_movimiento_id: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_movimiento_id(cls, value):
        if value <= 0:
            raise ValueError("El movimiento_id debe ser mayor que 0")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value
