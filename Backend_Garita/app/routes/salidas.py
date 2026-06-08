"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_Garita/app/routes/salidas.py

Descripción:
    Rutas para registrar salida real de una visita activa.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""

# IMPORTS: librerías y módulos usados por este archivo.
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime
from shared.timezone import ahora_gt

from shared.database import get_db
from shared.models import Visita, Visitante, Vehiculo, Vivienda, Residente
from app.schemas.salida_schema import SalidaCreate
from app.auth.dependencies import verificar_agente

# ROUTER: agrupa endpoints relacionados para registrarlos luego en main.py.
router = APIRouter()



# ENDPOINT: @router.put("/visitas/salida")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.put("/visitas/salida")

# FUNCIÓN registrar_salida: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def registrar_salida(
    data: SalidaCreate,
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    agente=Depends(verificar_agente)
):
    try:
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        visita = db.query(Visita).filter(Visita.id == data.visita_id).first()

        if not visita:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="La visita indicada no existe"
            )

        if visita.estado == "FINALIZADO":
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Esta visita ya tiene salida registrada"
            )

        if visita.fecha_salida is not None:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Esta visita ya tiene fecha de salida registrada"
            )

        visitante = None
        vehiculo = None
        vivienda = None
        residente = None

        if visita.visitante_id:
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
            visitante = db.query(Visitante).filter(Visitante.id == visita.visitante_id).first()

        if visita.vehiculo_id:
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
            vehiculo = db.query(Vehiculo).filter(Vehiculo.id == visita.vehiculo_id).first()

        if visita.vivienda_id:
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
            vivienda = db.query(Vivienda).filter(Vivienda.id == visita.vivienda_id).first()

        if visita.residente_id:
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
            residente = db.query(Residente).filter(Residente.id == visita.residente_id).first()

        visita.fecha_salida = ahora_gt()
        visita.estado = "FINALIZADO"

# COMMIT DB: confirma los cambios para guardarlos definitivamente en PostgreSQL.
        db.commit()
        db.refresh(visita)

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return {
            "mensaje": "Salida registrada correctamente",
            "visita": {
                "id": visita.id,
                "tipo_ingreso": visita.tipo_ingreso,
                "estado": visita.estado,
                "fecha_ingreso": visita.fecha_ingreso,
                "fecha_salida": visita.fecha_salida
            },
            "visitante": {
                "id": visitante.id,
                "nombre": visitante.nombre,
                "dpi": visitante.dpi,
                "pasaporte": visitante.pasaporte,
                "telefono": visitante.telefono,
                "correo": visitante.correo
            } if visitante else None,
            "vehiculo": {
                "id": vehiculo.id,
                "placa": vehiculo.placa
            } if vehiculo else None,
            "vivienda": {
                "id": vivienda.id,
                "numero_casa": vivienda.numero_casa,
                "direccion": vivienda.direccion,
                "estado": vivienda.estado
            } if vivienda else None,
            "residente": {
                "id": residente.id,
                "nombre": residente.nombre,
                "tipo_residente": residente.tipo_residente
            } if residente else None
        }

    except HTTPException:
        raise

    except Exception as e:
# ROLLBACK DB: revierte cambios si ocurre un error durante la operación.
        db.rollback()
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se pudo registrar la salida. Revise los datos ingresados."
        )



# ENDPOINT: @router.get("/visitas/activas")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.get("/visitas/activas")

# FUNCIÓN listar_visitas_activas: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def listar_visitas_activas(
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    agente=Depends(verificar_agente)
):
    visitas = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        db.query(Visita)
        .filter(Visita.estado == "ACTIVO")
        .order_by(Visita.fecha_ingreso.desc())
        .all()
    )

    resultado = []

    for visita in visitas:
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        visitante = db.query(Visitante).filter(Visitante.id == visita.visitante_id).first() if visita.visitante_id else None
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        vehiculo = db.query(Vehiculo).filter(Vehiculo.id == visita.vehiculo_id).first() if visita.vehiculo_id else None
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        vivienda = db.query(Vivienda).filter(Vivienda.id == visita.vivienda_id).first() if visita.vivienda_id else None
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        residente = db.query(Residente).filter(Residente.id == visita.residente_id).first() if visita.residente_id else None

        resultado.append({
            "visita_id": visita.id,
            "tipo_ingreso": visita.tipo_ingreso,
            "fecha_ingreso": visita.fecha_ingreso,
            "visitante": {
                "nombre": visitante.nombre,
                "dpi": visitante.dpi,
                "pasaporte": visitante.pasaporte
            } if visitante else None,
            "vehiculo": {
                "placa": vehiculo.placa
            } if vehiculo else None,
            "vivienda": {
                "id": vivienda.id,
                "numero_casa": vivienda.numero_casa,
                "direccion": vivienda.direccion
            } if vivienda else None,
            "residente": {
                "nombre": residente.nombre,
                "tipo_residente": residente.tipo_residente
            } if residente else None,
            "estado": visita.estado
        })

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return resultado
