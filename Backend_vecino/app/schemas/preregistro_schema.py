"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_vecino/app/schemas/preregistro_schema.py

Descripción:
    Esquemas y validaciones para crear y confirmar prerregistros.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""

# IMPORTS: librerías y módulos usados por este archivo.
from pydantic import BaseModel, EmailStr, field_validator, model_validator
import re
from datetime import datetime
from shared.timezone import ahora_gt
from typing import Optional



# CLASE PreregistroCreate: define una estructura de datos, esquema, modelo o componente lógico usado por el sistema.
class PreregistroCreate(BaseModel):
    vivienda_id: int
    residente_id: int
    nombre: str
    dpi: Optional[str] = None
    pasaporte: Optional[str] = None
    telefono: str
    correo: EmailStr
    placa: Optional[str] = None
    fecha_visita: str  # dd/mm/yyyy

    @field_validator("vivienda_id")

# FUNCIÓN validar_vivienda_id: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_vivienda_id(cls, value):
        if value <= 0:
            raise ValueError("El vivienda_id debe ser mayor que 0")
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @field_validator("nombre")

# FUNCIÓN validar_nombre: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_nombre(cls, value):
        value = value.strip()

        if not re.match(r"^[A-Za-zÁÉÍÓÚáéíóúñÑ ]+$", value):
            raise ValueError("El nombre solo debe contener letras")

        if len(value) < 3:
            raise ValueError("El nombre es demasiado corto")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @field_validator("dpi")

# FUNCIÓN validar_dpi: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_dpi(cls, value):
        if value is None:
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
            return value

        value = value.strip()

        if not value.isdigit():
            raise ValueError("El DPI debe contener solo números")

        if len(value) != 13:
            raise ValueError("El DPI debe tener exactamente 13 dígitos")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @field_validator("pasaporte")

# FUNCIÓN validar_pasaporte: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_pasaporte(cls, value):
        if value is None:
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
            return value

        value = value.strip().upper()

        if not re.match(r"^[A-Z0-9]{6,20}$", value):
            raise ValueError(
                "El pasaporte debe tener letras mayúsculas y números, entre 6 y 20 caracteres"
            )

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @field_validator("placa")

# FUNCIÓN validar_placa: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_placa(cls, value):
        if value is None:
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
            return value

        value = value.strip().upper()

        if value == "":
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
            return None

        if not re.match(r"^[A-Z0-9]{5,10}$", value):
            raise ValueError("Placa inválida")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @field_validator("fecha_visita")

# FUNCIÓN validar_fecha: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_fecha(cls, value):
        try:
            datetime.strptime(value, "%d/%m/%Y")
        except ValueError:
            raise ValueError("Formato de fecha inválido. Debe ser dd/mm/yyyy")
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @model_validator(mode="after")

# FUNCIÓN validar_documento_y_telefono: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_documento_y_telefono(self):
        if not self.dpi and not self.pasaporte:
            raise ValueError("Debe ingresar DPI o Pasaporte")

        if self.dpi and self.pasaporte:
            raise ValueError("Solo debe ingresar DPI o Pasaporte, no ambos")

        telefono = self.telefono.strip()

        if self.dpi:
            if not telefono.isdigit():
                raise ValueError("Si usa DPI, el teléfono debe contener solo números")

            if len(telefono) != 8:
                raise ValueError("Si usa DPI, el teléfono debe tener exactamente 8 dígitos")

        if self.pasaporte:
            if not re.match(r"^\+?[0-9]{8,20}$", telefono):
                raise ValueError(
                    "Si usa pasaporte, el teléfono debe tener entre 8 y 20 dígitos y puede incluir + al inicio"
                )

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return self



# CLASE ConfirmarPreregistro: define una estructura de datos, esquema, modelo o componente lógico usado por el sistema.
class ConfirmarPreregistro(BaseModel):
    preregistro_id: int
    correo_residente: EmailStr
    codigo_confirmacion: str
    confirmar: bool

    @field_validator("preregistro_id")

# FUNCIÓN validar_preregistro_id: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_preregistro_id(cls, value):
        if value <= 0:
            raise ValueError("El preregistro_id debe ser mayor que 0")
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @field_validator("codigo_confirmacion")

# FUNCIÓN validar_codigo_confirmacion: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_codigo_confirmacion(cls, value):
        value = value.strip().upper()

        if len(value) < 8:
            raise ValueError("El código de confirmación es demasiado corto")

        if not value.startswith("CONF-"):
            raise ValueError("El código de confirmación debe iniciar con CONF-")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value 
