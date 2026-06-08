"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_Garita/app/routes/proveedores.py

Descripción:
    Rutas para entrada y salida de proveedores frecuentes.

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
from shared.models import (
    ProveedorFrecuente,
    MovimientoProveedor,
    Vivienda
)
from app.schemas.proveedor_schema import EntradaProveedorCreate, SalidaProveedorCreate
from app.auth.dependencies import verificar_agente

# ROUTER: agrupa endpoints relacionados para registrarlos luego en main.py.
router = APIRouter()



# ENDPOINT: @router.post("/proveedores/entrada")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.post("/proveedores/entrada")

# FUNCIÓN registrar_entrada_proveedor: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def registrar_entrada_proveedor(
    data: EntradaProveedorCreate,
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    agente=Depends(verificar_agente)
):
    try:
        proveedor = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
            db.query(ProveedorFrecuente)
            .filter(ProveedorFrecuente.codigo_unico == data.codigo_unico)
            .first()
        )

        if not proveedor:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="El proveedor frecuente no existe"
            )

        if not proveedor.activo:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El proveedor frecuente está desactivado"
            )

        vivienda = None

        if data.vivienda_id:
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
            vivienda = db.query(Vivienda).filter(Vivienda.id == data.vivienda_id).first()

            if not vivienda:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="La vivienda indicada no existe"
                )

        movimiento_activo = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
            db.query(MovimientoProveedor)
            .filter(
                MovimientoProveedor.proveedor_id == proveedor.id,
                MovimientoProveedor.estado == "ACTIVO"
            )
            .first()
        )

        if movimiento_activo:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Este proveedor ya tiene una entrada activa pendiente de salida"
            )

        placa_usada = data.placa if data.placa else proveedor.placa_actual

        if not placa_usada:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Debe indicar una placa o el proveedor debe tener una placa actual registrada"
            )

        movimiento = MovimientoProveedor(
            proveedor_id=proveedor.id,
            vivienda_id=data.vivienda_id,

            placa=placa_usada,


            estado="ACTIVO",

            registrado_por=agente.get("id"),

            observacion=data.observacion
        )

# INSERCIÓN DB: se agrega un nuevo registro a la sesión de base de datos.
        db.add(movimiento)
# COMMIT DB: confirma los cambios para guardarlos definitivamente en PostgreSQL.
        db.commit()
        db.refresh(movimiento)

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return {
            "mensaje": "Entrada de proveedor registrada correctamente",
            "movimiento": {
                "id": movimiento.id,
                "proveedor_id": movimiento.proveedor_id,
                "vivienda_id": movimiento.vivienda_id,
                "placa": movimiento.placa,
                "empresa": proveedor.empresa if proveedor else None,
                "motivo": movimiento.observacion,
                "fecha_ingreso": movimiento.fecha_ingreso,
                "fecha_salida": movimiento.fecha_salida,
                "estado": movimiento.estado,
                "observacion": movimiento.observacion
            },
            "proveedor": {
                "id": proveedor.id,
                "nombre": proveedor.nombre,
                "empresa": proveedor.empresa,
                "tipo_servicio": proveedor.tipo_servicio,
                "codigo_unico": proveedor.codigo_unico,
                "placa_actual": proveedor.placa_actual,
                "activo": proveedor.activo
            },
            "vivienda": {
                "id": vivienda.id,
                "numero_casa": vivienda.numero_casa,
                "direccion": vivienda.direccion,
                "estado": vivienda.estado
            } if vivienda else None
        }

    except HTTPException:
        raise

    except Exception as e:
# ROLLBACK DB: revierte cambios si ocurre un error durante la operación.
        db.rollback()
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se pudo registrar la entrada del proveedor. Revise los datos ingresados."
        )



# ENDPOINT: @router.put("/proveedores/salida")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.put("/proveedores/salida")

# FUNCIÓN registrar_salida_proveedor: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def registrar_salida_proveedor(
    data: SalidaProveedorCreate,
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    agente=Depends(verificar_agente)
):
    try:
        movimiento = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
            db.query(MovimientoProveedor)
            .filter(MovimientoProveedor.id == data.movimiento_id)
            .first()
        )

        if not movimiento:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="El movimiento indicado no existe"
            )

        if movimiento.estado == "FINALIZADO":
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Este movimiento ya tiene salida registrada"
            )

        if movimiento.fecha_salida is not None:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Este movimiento ya tiene fecha de salida registrada"
            )

        proveedor = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
            db.query(ProveedorFrecuente)
            .filter(ProveedorFrecuente.id == movimiento.proveedor_id)
            .first()
        )

        vivienda = None

        if movimiento.vivienda_id:
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
            vivienda = db.query(Vivienda).filter(Vivienda.id == movimiento.vivienda_id).first()

        movimiento.fecha_salida = ahora_gt()
        movimiento.estado = "FINALIZADO"

# COMMIT DB: confirma los cambios para guardarlos definitivamente en PostgreSQL.
        db.commit()
        db.refresh(movimiento)

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return {
            "mensaje": "Salida de proveedor registrada correctamente",
            "movimiento": {
                "id": movimiento.id,
                "proveedor_id": movimiento.proveedor_id,
                "vivienda_id": movimiento.vivienda_id,
                "placa": movimiento.placa,
                "empresa": proveedor.empresa if proveedor else None,
                "motivo": movimiento.observacion,
                "fecha_ingreso": movimiento.fecha_ingreso,
                "fecha_salida": movimiento.fecha_salida,
                "estado": movimiento.estado,
                "observacion": movimiento.observacion
            },
            "proveedor": {
                "id": proveedor.id,
                "nombre": proveedor.nombre,
                "empresa": proveedor.empresa,
                "tipo_servicio": proveedor.tipo_servicio,
                "codigo_unico": proveedor.codigo_unico,
                "placa_actual": proveedor.placa_actual
            } if proveedor else None,
            "vivienda": {
                "id": vivienda.id,
                "numero_casa": vivienda.numero_casa,
                "direccion": vivienda.direccion,
                "estado": vivienda.estado
            } if vivienda else None
        }

    except HTTPException:
        raise

    except Exception as e:
# ROLLBACK DB: revierte cambios si ocurre un error durante la operación.
        db.rollback()
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se pudo registrar la salida del proveedor. Revise los datos ingresados."
        )



# ENDPOINT: @router.get("/proveedores/movimientos/activos")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.get("/proveedores/movimientos/activos")

# FUNCIÓN listar_movimientos_proveedores_activos: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def listar_movimientos_proveedores_activos(
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    agente=Depends(verificar_agente)
):
    movimientos = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        db.query(MovimientoProveedor)
        .filter(MovimientoProveedor.estado == "ACTIVO")
        .order_by(MovimientoProveedor.fecha_ingreso.desc())
        .all()
    )

    resultado = []

    for movimiento in movimientos:
        proveedor = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
            db.query(ProveedorFrecuente)
            .filter(ProveedorFrecuente.id == movimiento.proveedor_id)
            .first()
        )

        vivienda = None

        if movimiento.vivienda_id:
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
            vivienda = db.query(Vivienda).filter(Vivienda.id == movimiento.vivienda_id).first()

        resultado.append({
            "movimiento_id": movimiento.id,
            "placa": movimiento.placa,
            "empresa": proveedor.empresa if proveedor else None,
            "motivo": movimiento.observacion,
            "fecha_ingreso": movimiento.fecha_ingreso,
            "estado": movimiento.estado,
            "observacion": movimiento.observacion,
            "proveedor": {
                "id": proveedor.id,
                "nombre": proveedor.nombre,
                "empresa": proveedor.empresa,
                "tipo_servicio": proveedor.tipo_servicio,
                "codigo_unico": proveedor.codigo_unico
            } if proveedor else None,
            "vivienda": {
                "id": vivienda.id,
                "numero_casa": vivienda.numero_casa,
                "direccion": vivienda.direccion
            } if vivienda else None
        })

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return resultado



# ENDPOINT: @router.get("/proveedores/movimientos")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.get("/proveedores/movimientos")

# FUNCIÓN listar_movimientos_proveedores: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def listar_movimientos_proveedores(
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    agente=Depends(verificar_agente)
):
    movimientos = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        db.query(MovimientoProveedor)
        .order_by(MovimientoProveedor.fecha_ingreso.desc())
        .all()
    )

    resultado = []

    for movimiento in movimientos:
        proveedor = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
            db.query(ProveedorFrecuente)
            .filter(ProveedorFrecuente.id == movimiento.proveedor_id)
            .first()
        )

        vivienda = None

        if movimiento.vivienda_id:
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
            vivienda = db.query(Vivienda).filter(Vivienda.id == movimiento.vivienda_id).first()

        resultado.append({
            "movimiento_id": movimiento.id,
            "placa": movimiento.placa,
            "empresa": proveedor.empresa if proveedor else None,
            "motivo": movimiento.observacion,
            "fecha_ingreso": movimiento.fecha_ingreso,
            "fecha_salida": movimiento.fecha_salida,
            "estado": movimiento.estado,
            "observacion": movimiento.observacion,
            "proveedor": {
                "id": proveedor.id,
                "nombre": proveedor.nombre,
                "empresa": proveedor.empresa,
                "tipo_servicio": proveedor.tipo_servicio,
                "codigo_unico": proveedor.codigo_unico,
                "placa_actual": proveedor.placa_actual
            } if proveedor else None,
            "vivienda": {
                "id": vivienda.id,
                "numero_casa": vivienda.numero_casa,
                "direccion": vivienda.direccion
            } if vivienda else None
        })

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return resultado
