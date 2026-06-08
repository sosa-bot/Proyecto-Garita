"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_vecino/app/routes/historial.py

Descripción:
    Rutas para consultar historial de visitas y prerregistros de una vivienda/residente.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""

# IMPORTS: librerías y módulos usados por este archivo.
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from shared.database import get_db
from shared.models import Preregistro, Residente, Vivienda
from app.auth.dependencies import verificar_usuario_vecino

# ROUTER: agrupa endpoints relacionados para registrarlos luego en main.py.
router = APIRouter()



# ENDPOINT: @router.get("/historial")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.get("/historial")

# FUNCIÓN ver_historial: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def ver_historial(
    vivienda_id: int,
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    usuario=Depends(verificar_usuario_vecino)
):
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
    vivienda = db.query(Vivienda).filter(Vivienda.id == vivienda_id).first()

    if not vivienda:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="La vivienda indicada no existe"
        )

    residente = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        db.query(Residente)
        .filter(
            Residente.vivienda_id == vivienda_id,
            Residente.vigente == True
        )
        .first()
    )

    if not residente:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="La vivienda no tiene residente vigente"
        )

    registros = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        db.query(Preregistro)
        .filter(
            Preregistro.vivienda_id == vivienda_id,
            Preregistro.residente_id == residente.id
        )
        .order_by(Preregistro.fecha_visita.desc())
        .all()
    )

    resultado = []

    for r in registros:
        resultado.append({
            "id": r.id,
            "vivienda_id": r.vivienda_id,
            "residente_id": r.residente_id,
            "visitante_nombre": r.visitante_nombre,
            "dpi": r.dpi,
            "pasaporte": r.pasaporte,
            "telefono": r.telefono,
            "correo": r.correo,
            "placa": r.placa,
            "fecha_visita": r.fecha_visita.strftime("%d/%m/%Y"),
            "fecha_expiracion": r.fecha_expiracion.strftime("%d/%m/%Y"),
            "qr_codigo": r.qr_codigo,
            "codigo_manual": r.codigo_manual,
            "confirmado": r.confirmado,
            "usado": r.usado,
            "estado": r.estado
        })

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return resultado
