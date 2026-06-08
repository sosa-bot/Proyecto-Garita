"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_Garita/app/routes/auth.py

Descripción:
    Ruta de login del agente de garita. Devuelve token si el usuario existe y tiene rol AGENTE.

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
from app.schemas.login_schema import LoginCreate
from app.auth.security import verify_password
from app.auth.jwt import crear_token

# ROUTER: agrupa endpoints relacionados para registrarlos luego en main.py.
router = APIRouter()



# ENDPOINT: @router.post("/login")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.post("/login")

# FUNCIÓN login: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def login(data: LoginCreate, db: Session = Depends(get_db)):
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
    usuario = db.query(Usuario).filter(
        Usuario.correo == str(data.correo)
    ).first()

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

    if usuario.rol != "AGENTE":
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Este login es solo para agentes de garita"
        )

    token = crear_token({
        "id": usuario.id,
        "correo": usuario.correo,
        "rol": usuario.rol
    })

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return {
        "access_token": token,
        "token_type": "bearer",
        "rol": usuario.rol
    }
