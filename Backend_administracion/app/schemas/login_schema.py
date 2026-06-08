"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_administracion/app/schemas/login_schema.py

Descripción:
    Esquema de datos para login: correo y contraseña.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""

# IMPORTS: librerías y módulos usados por este archivo.
from pydantic import BaseModel, EmailStr


# CLASE LoginCreate: define una estructura de datos, esquema, modelo o componente lógico usado por el sistema.
class LoginCreate(BaseModel):
    correo: EmailStr
    password: str
