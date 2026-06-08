"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_vecino/app/auth/security.py

Descripción:
    Funciones para verificar contraseñas hasheadas del vecino.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""

# IMPORTS: librerías y módulos usados por este archivo.
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# FUNCIÓN hash_password: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def hash_password(password: str):
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return pwd_context.hash(password)


# FUNCIÓN verify_password: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def verify_password(plain: str, hashed: str):
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return pwd_context.verify(plain, hashed)
