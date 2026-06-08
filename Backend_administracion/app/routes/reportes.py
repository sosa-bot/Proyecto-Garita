"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_administracion/app/routes/reportes.py

Descripción:
    Rutas de reportes generales del sistema: viviendas, residentes, visitas, placas y proveedores.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""

# IMPORTS: librerías y módulos usados por este archivo.
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.auth.dependencies import verificar_admin
from shared.database import get_db
from shared.models import Visita, Visitante, Vehiculo, Vivienda, Residente, Preregistro

# ROUTER: agrupa endpoints relacionados para registrarlos luego en main.py.
router = APIRouter()


# ENDPOINT: @router.get("/reportes")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.get("/reportes")

# FUNCIÓN obtener_reportes: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def obtener_reportes(admin=Depends(verificar_admin)):
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return {"mensaje": "Lista de reportes"}


# ENDPOINT: @router.get("/reportes/historial-visitas")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.get("/reportes/historial-visitas")

# FUNCIÓN historial_visitas: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def historial_visitas(
    vivienda_id: int | None = Query(default=None),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    admin=Depends(verificar_admin)
):
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
    consulta = db.query(Visita).order_by(Visita.fecha_ingreso.desc())

    if vivienda_id:
        consulta = consulta.filter(Visita.vivienda_id == vivienda_id)

    visitas = consulta.all()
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
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        preregistro = db.query(Preregistro).filter(Preregistro.id == visita.preregistro_id).first() if visita.preregistro_id else None

        resultado.append({
            "id": visita.id,
            "tipo_ingreso": visita.tipo_ingreso,
            "tipo_vehiculo": visita.tipo_vehiculo,
            "estado": visita.estado,
            "fecha_ingreso": visita.fecha_ingreso,
            "fecha_salida": visita.fecha_salida,
            "visitante": {
                "id": visitante.id if visitante else None,
                "nombre": visitante.nombre if visitante else (preregistro.visitante_nombre if preregistro else None),
                "dpi": visitante.dpi if visitante else (preregistro.dpi if preregistro else None),
                "pasaporte": visitante.pasaporte if visitante else (preregistro.pasaporte if preregistro else None),
                "telefono": visitante.telefono if visitante else (preregistro.telefono if preregistro else None),
                "correo": visitante.correo if visitante else (preregistro.correo if preregistro else None)
            },
            "vehiculo": {
                "id": vehiculo.id if vehiculo else None,
                "placa": vehiculo.placa if vehiculo else (preregistro.placa if preregistro else None)
            },
            "vivienda": {
                "id": vivienda.id if vivienda else None,
                "numero_casa": vivienda.numero_casa if vivienda else None,
                "direccion": vivienda.direccion if vivienda else None
            },
            "residente": {
                "id": residente.id if residente else None,
                "nombre": residente.nombre if residente else None,
                "correo": residente.correo if residente else None,
                "tipo_residente": residente.tipo_residente if residente else None
            }
        })

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return resultado
