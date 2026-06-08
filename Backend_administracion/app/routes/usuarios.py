"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_administracion/app/routes/usuarios.py

Descripción:
    Rutas para gestionar usuarios del sistema y consultar usuarios por rol.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""

# IMPORTS: librerías y módulos usados por este archivo.
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from shared.database import get_db

from app.schemas.usuario_schema import UsuarioCreate
from app.services.administrador_service import crear_usuario
from app.auth.dependencies import verificar_admin

# ROUTER: agrupa endpoints relacionados para registrarlos luego en main.py.
router = APIRouter()


# ENDPOINT: @router.post("/usuarios")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.post("/usuarios")

# FUNCIÓN registrar_usuario: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def registrar_usuario(
    usuario: UsuarioCreate,
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    admin=Depends(verificar_admin)
):
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return crear_usuario(db, usuario)


# ENDPOINT: @router.get("/usuarios")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.get("/usuarios")

# FUNCIÓN obtener_usuarios: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def obtener_usuarios(
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    admin=Depends(verificar_admin)
):
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return {"mensaje": "Lista de usuarios"}
