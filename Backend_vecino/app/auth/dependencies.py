"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_vecino/app/auth/dependencies.py

Descripción:
    Dependencias de seguridad del backend vecino. Valida JWT y restringe acceso al rol VECINO.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""

# IMPORTS: librerías y módulos usados por este archivo.
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
import os

security = HTTPBearer()

SECRET_KEY = os.getenv("SECRET_KEY", "secret")
ALGORITHM = os.getenv("ALGORITHM", "HS256")


# FUNCIÓN verificar_usuario_vecino: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def verificar_usuario_vecino(
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    token = credentials.credentials

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado"
        )

    if payload.get("rol") != "VECINO":
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acceso denegado. Solo vecinos."
        )

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return payload
