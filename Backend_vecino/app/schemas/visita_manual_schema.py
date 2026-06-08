"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_vecino/app/schemas/visita_manual_schema.py

Descripción:
    Esquemas para responder o gestionar solicitudes de visita manual.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""

# IMPORTS: librerías y módulos usados por este archivo.
from pydantic import BaseModel, EmailStr, field_validator



# CLASE ConfirmarVisitaManualRequest: define una estructura de datos, esquema, modelo o componente lógico usado por el sistema.
class ConfirmarVisitaManualRequest(BaseModel):
    solicitud_id: int
    nombre_residente: str
    correo_residente: EmailStr
    codigo_autorizacion: str
    autorizar: bool

    @field_validator("nombre_residente")

# FUNCIÓN validar_nombre_residente: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_nombre_residente(cls, value):
        value = value.strip()
        if len(value) < 3:
            raise ValueError("El nombre del residente es obligatorio")
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @field_validator("solicitud_id")

# FUNCIÓN validar_solicitud_id: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_solicitud_id(cls, value):
        if value <= 0:
            raise ValueError("El solicitud_id debe ser mayor que 0")
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @field_validator("codigo_autorizacion")

# FUNCIÓN validar_codigo_autorizacion: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_codigo_autorizacion(cls, value):
        value = value.strip().upper()

        if not value.startswith("AUT-"):
            raise ValueError("El código de autorización debe iniciar con AUT-")

        if len(value) < 8:
            raise ValueError("El código de autorización es demasiado corto")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value 
