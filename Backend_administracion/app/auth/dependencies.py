"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_administracion/app/auth/dependencies.py

Descripción:
    Dependencias de seguridad del backend administrativo. Valida JWT y restringe acceso al rol ADMIN.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""

# Primero se importan las librerías necesarias
# IMPORTS: librerías y módulos usados por este archivo.
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
import os

# Después se crea el esquema de seguridad
security = HTTPBearer() #Esto indica que la autenticación se realizará utilizando un token Bearer en el encabezado Authorization

# Luego se obtienen las variables de entorno
SECRET_KEY = os.getenv("SECRET_KEY", "secret")
ALGORITHM = os.getenv("ALGORITHM", "HS256")

# La funcion principal es: Esta función se ejecuta antes de permitir el acceso a una ruta protegida

# FUNCIÓN verificar_admin: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def verificar_admin(
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
# Primero se obtiene el token
    token = credentials.credentials
# Después se intenta decodificar el token:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
# Si el token es inválido o está expirado, se genera una excepción
    except JWTError:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado"
        )
# Luego se valida el rol del usuario
    if payload.get("rol") != "ADMIN":
        # Si el rol no es “ADMIN”, se devuelve un error:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, # Este error 403 significa que el usuario sí está autenticado, pero no tiene permisos suficientes
            detail="Acceso denegado. Solo administradores."
        )
# Se retorna la información contenida en el token para poder utilizarla dentro de la ruta protegida
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return payload
