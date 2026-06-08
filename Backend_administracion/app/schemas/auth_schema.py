"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_administracion/app/schemas/auth_schema.py

Descripción:
    Esquemas Pydantic para datos de autenticación administrativa.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""

# IMPORTS: librerías y módulos usados por este archivo.
from pydantic import BaseModel, EmailStr



# CLASE LoginRequest: define una estructura de datos, esquema, modelo o componente lógico usado por el sistema.
class LoginRequest(BaseModel):
    correo: EmailStr
    password: str



# CLASE LoginResponse: define una estructura de datos, esquema, modelo o componente lógico usado por el sistema.
class LoginResponse(BaseModel):
    mensaje: str
    access_token: str
    token_type: str
    usuario_id: int
    nombre: str
    correo: str
    rol: str
