"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_Garita/app/auth/jwt.py

Descripción:
    Funciones para crear y verificar tokens JWT usados por garita.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""

# IMPORTS: librerías y módulos usados por este archivo.
from jose import jwt, JWTError
from datetime import datetime, timedelta
from shared.timezone import ahora_gt
import os

SECRET_KEY = os.getenv("SECRET_KEY", "secret")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 120



# FUNCIÓN crear_token: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def crear_token(data: dict):
    data_copy = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    data_copy.update({"exp": expire})

    token = jwt.encode(data_copy, SECRET_KEY, algorithm=ALGORITHM)
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return token



# FUNCIÓN verificar_token: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def verificar_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return payload
    except JWTError:
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return None
