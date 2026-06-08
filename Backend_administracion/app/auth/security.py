"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_administracion/app/auth/security.py

Descripción:
    Funciones de cifrado y verificación de contraseñas con bcrypt.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""

# Primero se importa la librería necesaria
# IMPORTS: librerías y módulos usados por este archivo.
from passlib.context import CryptContext
# Se configura el contexto de cifrado
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# La función encargada de convertir una contraseña en texto cifrado es:

# FUNCIÓN hash_password: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def hash_password(password: str): # Esta función recibe una contraseña en texto plano
    return pwd_context.hash(password) # El método hash() genera una versión cifrada de la contraseña utilizando bcrypt



# FUNCIÓN verify_password: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def verify_password(password_plano: str, password_hash: str):
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return pwd_context.verify(password_plano, password_hash)
