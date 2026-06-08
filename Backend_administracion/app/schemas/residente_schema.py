"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_administracion/app/schemas/residente_schema.py

Descripción:
    Esquemas de validación para residentes: vivienda, correo, teléfono, tipo y vigencia.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""

# IMPORTS: librerías y módulos usados por este archivo.
from pydantic import BaseModel, field_validator
from typing import Optional
import re



# CLASE ResidenteCreate: define una estructura de datos, esquema, modelo o componente lógico usado por el sistema.
class ResidenteCreate(BaseModel):
    vivienda_id: int
    nombre: str
    correo: str
    telefono: str
    tipo_residente: str  # PROPIETARIO o ARRENDATARIO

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

        if value == "****":
            raise ValueError("Para registrar casa desocupada se usará otro proceso")

        if len(value) < 3:
            raise ValueError("El nombre debe tener al menos 3 caracteres")

        if not re.match(r"^[A-Za-zÁÉÍÓÚáéíóúñÑ ]+$", value):
            raise ValueError("El nombre solo debe contener letras y espacios")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @field_validator("correo")

# FUNCIÓN validar_correo: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_correo(cls, value):
        value = value.strip().lower()

        dominios_validos = [
            "@gmail.com",
            "@outlook.com",
            "@hotmail.com",
            "@yahoo.com",
            "@icloud.com",
            "@proton.me",
            "@protonmail.com"
        ]

        if "@" not in value:
            raise ValueError("Correo inválido. Falta @")

        if not any(value.endswith(dominio) for dominio in dominios_validos):
            raise ValueError("Correo inválido. Usa un dominio permitido")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @field_validator("telefono")

# FUNCIÓN validar_telefono: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_telefono(cls, value):
        value = value.strip()

        if not re.match(r"^\+?[0-9]{8,20}$", value):
            raise ValueError("El teléfono debe tener entre 8 y 20 dígitos y puede incluir + al inicio")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @field_validator("tipo_residente")

# FUNCIÓN validar_tipo_residente: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_tipo_residente(cls, value):
        value = value.strip().upper()

        if value not in ["PROPIETARIO", "ARRENDATARIO"]:
            raise ValueError("El tipo de residente debe ser PROPIETARIO o ARRENDATARIO")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value



# CLASE ResidenteResponse: define una estructura de datos, esquema, modelo o componente lógico usado por el sistema.
class ResidenteResponse(BaseModel):
    id: int
    vivienda_id: int
    nombre: str
    correo: Optional[str]
    telefono: Optional[str]
    tipo_residente: str
    vigente: bool


# CLASE Config: define una estructura de datos, esquema, modelo o componente lógico usado por el sistema.
    class Config:
        from_attributes = True



# CLASE CasaDesocupadaCreate: define una estructura de datos, esquema, modelo o componente lógico usado por el sistema.
class CasaDesocupadaCreate(BaseModel):
    vivienda_id: int
    nombre: str = "****"

    @field_validator("vivienda_id")

# FUNCIÓN validar_vivienda_id: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_vivienda_id(cls, value):
        if value <= 0:
            raise ValueError("El vivienda_id debe ser mayor que 0")
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @field_validator("nombre")

# FUNCIÓN validar_nombre_desocupado: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_nombre_desocupado(cls, value):
        value = value.strip()

        if value != "****":
            raise ValueError("Para marcar una casa como desocupada, el nombre debe ser ****")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value
    

# CLASE ResidenteUpdate: define una estructura de datos, esquema, modelo o componente lógico usado por el sistema.
class ResidenteUpdate(BaseModel):
    vivienda_id: int
    nombre: str
    correo: str
    telefono: str
    tipo_residente: str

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

        if value == "****":
            raise ValueError("Para marcar casa desocupada se usa el proceso de desocupar vivienda")

        if len(value) < 3:
            raise ValueError("El nombre debe tener al menos 3 caracteres")

        if not re.match(r"^[A-Za-zÁÉÍÓÚáéíóúñÑ ]+$", value):
            raise ValueError("El nombre solo debe contener letras y espacios")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @field_validator("correo")

# FUNCIÓN validar_correo: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_correo(cls, value):
        value = value.strip().lower()

        dominios_validos = [
            "@gmail.com",
            "@outlook.com",
            "@hotmail.com",
            "@yahoo.com",
            "@icloud.com",
            "@proton.me",
            "@protonmail.com"
        ]

        if "@" not in value:
            raise ValueError("Correo inválido. Falta @")

        if not any(value.endswith(dominio) for dominio in dominios_validos):
            raise ValueError("Correo inválido. Usa un dominio permitido")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @field_validator("telefono")

# FUNCIÓN validar_telefono: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_telefono(cls, value):
        value = value.strip()

        if not re.match(r"^\+?[0-9]{8,20}$", value):
            raise ValueError("El teléfono debe tener entre 8 y 20 dígitos y puede incluir + al inicio")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @field_validator("tipo_residente")

# FUNCIÓN validar_tipo_residente: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_tipo_residente(cls, value):
        value = value.strip().upper()

        if value not in ["PROPIETARIO", "ARRENDATARIO"]:
            raise ValueError("El tipo de residente debe ser PROPIETARIO o ARRENDATARIO")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value


# CLASE ResidenteEditById: define una estructura de datos, esquema, modelo o componente lógico usado por el sistema.
class ResidenteEditById(BaseModel):
    nombre: str
    correo: str
    telefono: str
    tipo_residente: str

    @field_validator("nombre")

# FUNCIÓN validar_nombre_edit: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_nombre_edit(cls, value):
        value = value.strip()
        if value == "****":
            raise ValueError("Para desocupar se usa el botón de desactivar/desocupar")
        if len(value) < 3:
            raise ValueError("El nombre debe tener al menos 3 caracteres")
        if not re.match(r"^[A-Za-zÁÉÍÓÚáéíóúñÑ ]+$", value):
            raise ValueError("El nombre solo debe contener letras y espacios")
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @field_validator("correo")

# FUNCIÓN validar_correo_edit: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_correo_edit(cls, value):
        value = value.strip().lower()
        dominios_validos = ["@gmail.com", "@outlook.com", "@hotmail.com", "@yahoo.com", "@icloud.com", "@proton.me", "@protonmail.com"]
        if "@" not in value:
            raise ValueError("Correo inválido. Falta @")
        if not any(value.endswith(dominio) for dominio in dominios_validos):
            raise ValueError("Correo inválido. Usa un dominio permitido")
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @field_validator("telefono")

# FUNCIÓN validar_telefono_edit: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_telefono_edit(cls, value):
        value = value.strip()
        if not re.match(r"^\+?[0-9]{8,20}$", value):
            raise ValueError("El teléfono debe tener entre 8 y 20 dígitos y puede incluir + al inicio")
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @field_validator("tipo_residente")

# FUNCIÓN validar_tipo_residente_edit: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_tipo_residente_edit(cls, value):
        value = value.strip().upper()
        if value not in ["PROPIETARIO", "ARRENDATARIO"]:
            raise ValueError("El tipo de residente debe ser PROPIETARIO o ARRENDATARIO")
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value
