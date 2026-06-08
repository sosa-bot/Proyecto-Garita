"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_administracion/app/routes/auth.py

Descripción:
    Rutas de inicio de sesión administrativo. Verifica credenciales reales en PostgreSQL y devuelve token JWT.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""

# IMPORTS: librerías y módulos usados por este archivo.
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from shared.database import get_db
from shared.models import Usuario

from app.schemas.auth_schema import LoginRequest, LoginResponse
from app.auth.security import verify_password
from app.auth.jwt import crear_token

# ROUTER: agrupa endpoints relacionados para registrarlos luego en main.py.
router = APIRouter()


# ENDPOINT: @router.post("/login", response_model=LoginResponse)
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.post("/login", response_model=LoginResponse)

# FUNCIÓN login_admin: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def login_admin(
    data: LoginRequest,
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db)
):
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
    usuario = db.query(Usuario).filter(Usuario.correo == data.correo).first()

    if not usuario:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Correo o contraseña incorrectos"
        )

    if not verify_password(data.password, usuario.password):
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Correo o contraseña incorrectos"
        )

    if usuario.rol != "ADMIN":
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acceso denegado. Solo administradores pueden iniciar sesión aquí."
        )

    if usuario.activo is False:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="El usuario administrador está inactivo"
        )

    token = crear_token({
        "sub": str(usuario.id),
        "correo": usuario.correo,
        "rol": usuario.rol
    })

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return {
        "mensaje": "Login de administración exitoso",
        "access_token": token,
        "token_type": "bearer",
        "usuario_id": usuario.id,
        "nombre": usuario.nombre,
        "correo": usuario.correo,
        "rol": usuario.rol
    }
