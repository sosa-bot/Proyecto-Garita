"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_Garita/app/routes/placas.py

Descripción:
    Rutas para buscar placas y rastrear a qué vivienda o visita se asociaron.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""

# IMPORTS: librerías y módulos usados por este archivo.
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from shared.database import get_db
from shared.models import (
    Vehiculo,
    Visita,
    Vivienda,
    MovimientoProveedor,
)
from app.schemas.placa_schema import PlacaBuscarRequest
from app.auth.dependencies import verificar_agente

# ROUTER: agrupa endpoints relacionados para registrarlos luego en main.py.
router = APIRouter()



# FUNCIÓN datos_vivienda_publicos: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def datos_vivienda_publicos(vivienda: Vivienda | None):
    """
    Devuelve únicamente los datos no confidenciales de una vivienda.

    La búsqueda por placa en garita debe responder a qué casa fue asociado
    el vehículo, sin exponer datos personales del visitante o residente.
    """
    if not vivienda:
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return None

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return {
        "numero_casa": vivienda.numero_casa,
        "direccion": vivienda.direccion,
        "descripcion": vivienda.descripcion,
    }



# ENDPOINT: @router.post("/placas/buscar")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.post("/placas/buscar")

# FUNCIÓN buscar_placa: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def buscar_placa(
    data: PlacaBuscarRequest,
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    agente=Depends(verificar_agente)
):
    placa = data.placa.strip().upper()

    # 1. Buscar la última visita registrada con esa placa.
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
    vehiculo = db.query(Vehiculo).filter(Vehiculo.placa == placa).first()

    if vehiculo:
        visita = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
            db.query(Visita)
            .filter(Visita.vehiculo_id == vehiculo.id)
            .order_by(Visita.fecha_ingreso.desc())
            .first()
        )

        if visita and visita.vivienda_id:
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
            vivienda = db.query(Vivienda).filter(Vivienda.id == visita.vivienda_id).first()
            vivienda_publica = datos_vivienda_publicos(vivienda)

            if vivienda_publica:
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
                return {
                    "mensaje": "Placa consultada correctamente",
                    "placa_buscada": placa,
                    "vivienda": vivienda_publica,
                }

    # 2. Si no fue una visita normal, revisar movimientos de proveedores.
    movimiento = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        db.query(MovimientoProveedor)
        .filter(MovimientoProveedor.placa == placa)
        .order_by(MovimientoProveedor.fecha_ingreso.desc())
        .first()
    )

    if movimiento and movimiento.vivienda_id:
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        vivienda = db.query(Vivienda).filter(Vivienda.id == movimiento.vivienda_id).first()
        vivienda_publica = datos_vivienda_publicos(vivienda)

        if vivienda_publica:
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
            return {
                "mensaje": "Placa consultada correctamente",
                "placa_buscada": placa,
                "vivienda": vivienda_publica,
            }

# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="No se encontró una vivienda asociada a esta placa"
    )
