"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_administracion/app/schemas/usuario_schema.py

Descripción:
    Esquemas de validación para crear o consultar usuarios.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""

# IMPORTS: librerías y módulos usados por este archivo.
from pydantic import BaseModel, EmailStr, field_validator



# CLASE UsuarioCreate: define una estructura de datos, esquema, modelo o componente lógico usado por el sistema.
class UsuarioCreate(BaseModel):
    nombre: str
    correo: EmailStr
    password: str
    rol: str

    @field_validator("nombre")

# FUNCIÓN validar_nombre: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_nombre(cls, value):
        value = value.strip()

        if len(value) < 3:
            raise ValueError("El nombre debe tener al menos 3 caracteres")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @field_validator("password")

# FUNCIÓN validar_password: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_password(cls, value):
        if len(value) < 6:
            raise ValueError("La contraseña debe tener al menos 6 caracteres")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @field_validator("rol")

# FUNCIÓN validar_rol: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_rol(cls, value):
        value = value.strip().upper()

        if value not in ["ADMIN", "AGENTE", "VECINO"]:
            raise ValueError("El rol debe ser ADMIN, AGENTE o VECINO")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value
