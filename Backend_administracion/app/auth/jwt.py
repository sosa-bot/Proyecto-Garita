"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_administracion/app/auth/jwt.py

Descripción:
    Funciones para crear y verificar tokens JWT usados por administración.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""

# Primero se importan las librerías necesarias
# IMPORTS: librerías y módulos usados por este archivo.
from jose import jwt, JWTError
from datetime import datetime, timedelta
from shared.timezone import ahora_gt
import os

# Luego se definen las configuraciones principales:
SECRET_KEY = os.getenv("SECRET_KEY", "secret")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_HOURS = 2

# La función encargada de generar el token es:

# FUNCIÓN crear_token: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def crear_token(data: dict): # Esta función recibe información del usuario en formato diccionario
    datos = data.copy() # Se hace una copia de los datos:
    expiracion = datetime.utcnow() + timedelta(hours=ACCESS_TOKEN_EXPIRE_HOURS) # Después se calcula la fecha de expiración

# En esta parte se agrega la expiración al token
    datos.update({"exp": expiracion})
# Después se genera el token JWT
    token = jwt.encode(datos, SECRET_KEY, algorithm=ALGORITHM)

# Se devuelve el token generado para ser utilizado en la autenticación del usuario
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return token

# La segunda función sirve para validar si un token es correcto y no ha expirado.

# FUNCIÓN verificar_token: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def verificar_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM]) # Luego se intenta decodificar
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return payload

    except JWTError: # Si ocurre un error durante la validación
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return None # indicando que el token es inválido o ya expiró
