"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_administracion/app/routes/proveedores.py

Descripción:
    Rutas administrativas para proveedores frecuentes, placa actual e historial de placas.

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
from shared.timezone import ahora_gt
import secrets

from shared.database import get_db
from shared.models import ProveedorFrecuente, ProveedorPlacaHistorial
from app.schemas.proveedor_schema import ProveedorCreate, ProveedorUpdatePlaca
from app.auth.dependencies import verificar_admin

# ROUTER: agrupa endpoints relacionados para registrarlos luego en main.py.
router = APIRouter()



# FUNCIÓN generar_codigo_proveedor: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def generar_codigo_proveedor():
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return f"PROV-{secrets.token_hex(4).upper()}"



# ENDPOINT: @router.post("/proveedores")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.post("/proveedores")

# FUNCIÓN registrar_proveedor: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def registrar_proveedor(
    data: ProveedorCreate,
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    admin=Depends(verificar_admin)
):
    try:
        codigo_unico = generar_codigo_proveedor()

# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        while db.query(ProveedorFrecuente).filter(
            ProveedorFrecuente.codigo_unico == codigo_unico
        ).first():
            codigo_unico = generar_codigo_proveedor()

        proveedor = ProveedorFrecuente(
            nombre=data.nombre,
            empresa=data.empresa,
            tipo_servicio=data.tipo_servicio,
            codigo_unico=codigo_unico,
            placa_actual=data.placa_actual,
            activo=True
        )

# INSERCIÓN DB: se agrega un nuevo registro a la sesión de base de datos.
        db.add(proveedor)
# COMMIT DB: confirma los cambios para guardarlos definitivamente en PostgreSQL.
        db.commit()
        db.refresh(proveedor)

        if data.placa_actual:
            historial_placa = ProveedorPlacaHistorial(
                proveedor_id=proveedor.id,
                placa=data.placa_actual,
                vigente=True
            )

# INSERCIÓN DB: se agrega un nuevo registro a la sesión de base de datos.
            db.add(historial_placa)
# COMMIT DB: confirma los cambios para guardarlos definitivamente en PostgreSQL.
            db.commit()
            db.refresh(historial_placa)

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return {
            "mensaje": "Proveedor frecuente registrado correctamente",
            "proveedor": {
                "id": proveedor.id,
                "nombre": proveedor.nombre,
                "empresa": proveedor.empresa,
                "tipo_servicio": proveedor.tipo_servicio,
                "codigo_unico": proveedor.codigo_unico,
                "placa_actual": proveedor.placa_actual,
                "activo": proveedor.activo,
                "created_at": proveedor.created_at
            }
        }

    except Exception as e:
# ROLLBACK DB: revierte cambios si ocurre un error durante la operación.
        db.rollback()
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se pudo registrar el proveedor. Revise los datos ingresados."
        )



# ENDPOINT: @router.get("/proveedores")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.get("/proveedores")

# FUNCIÓN listar_proveedores: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def listar_proveedores(
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    admin=Depends(verificar_admin)
):
    proveedores = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        db.query(ProveedorFrecuente)
        .order_by(ProveedorFrecuente.id.asc())
        .all()
    )

    resultado = []

    for proveedor in proveedores:
        resultado.append({
            "id": proveedor.id,
            "nombre": proveedor.nombre,
            "empresa": proveedor.empresa,
            "tipo_servicio": proveedor.tipo_servicio,
            "codigo_unico": proveedor.codigo_unico,
            "placa_actual": proveedor.placa_actual,
            "activo": proveedor.activo,
            "created_at": proveedor.created_at
        })

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return resultado



# ENDPOINT: @router.get("/proveedores/{proveedor_id}")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.get("/proveedores/{proveedor_id}")

# FUNCIÓN obtener_proveedor: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def obtener_proveedor(
    proveedor_id: int,
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    admin=Depends(verificar_admin)
):
    proveedor = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        db.query(ProveedorFrecuente)
        .filter(ProveedorFrecuente.id == proveedor_id)
        .first()
    )

    if not proveedor:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El proveedor no existe"
        )

    historial_placas = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        db.query(ProveedorPlacaHistorial)
        .filter(ProveedorPlacaHistorial.proveedor_id == proveedor.id)
        .order_by(ProveedorPlacaHistorial.fecha_inicio.desc())
        .all()
    )

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return {
        "proveedor": {
            "id": proveedor.id,
            "nombre": proveedor.nombre,
            "empresa": proveedor.empresa,
            "tipo_servicio": proveedor.tipo_servicio,
            "codigo_unico": proveedor.codigo_unico,
            "placa_actual": proveedor.placa_actual,
            "activo": proveedor.activo,
            "created_at": proveedor.created_at
        },
        "historial_placas": [
            {
                "id": h.id,
                "placa": h.placa,
                "fecha_inicio": h.fecha_inicio,
                "fecha_fin": h.fecha_fin,
                "vigente": h.vigente
            }
            for h in historial_placas
        ]
    }



# ENDPOINT: @router.put("/proveedores/actualizar-placa")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.put("/proveedores/actualizar-placa")

# FUNCIÓN actualizar_placa_proveedor: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def actualizar_placa_proveedor(
    data: ProveedorUpdatePlaca,
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    admin=Depends(verificar_admin)
):
    try:
        proveedor = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
            db.query(ProveedorFrecuente)
            .filter(ProveedorFrecuente.id == data.proveedor_id)
            .first()
        )

        if not proveedor:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="El proveedor no existe"
            )

        if proveedor.placa_actual == data.nueva_placa:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="La nueva placa es igual a la placa actual"
            )

        placa_vigente = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
            db.query(ProveedorPlacaHistorial)
            .filter(
                ProveedorPlacaHistorial.proveedor_id == proveedor.id,
                ProveedorPlacaHistorial.vigente == True
            )
            .first()
        )

        if placa_vigente:
            placa_vigente.vigente = False
            placa_vigente.fecha_fin = ahora_gt()

        proveedor.placa_actual = data.nueva_placa

        nueva_placa_historial = ProveedorPlacaHistorial(
            proveedor_id=proveedor.id,
            placa=data.nueva_placa,
            vigente=True
        )

# INSERCIÓN DB: se agrega un nuevo registro a la sesión de base de datos.
        db.add(nueva_placa_historial)
# COMMIT DB: confirma los cambios para guardarlos definitivamente en PostgreSQL.
        db.commit()
        db.refresh(proveedor)

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return {
            "mensaje": "Placa del proveedor actualizada correctamente",
            "proveedor": {
                "id": proveedor.id,
                "nombre": proveedor.nombre,
                "codigo_unico": proveedor.codigo_unico,
                "placa_actual": proveedor.placa_actual
            }
        }

    except HTTPException:
        raise

    except Exception as e:
# ROLLBACK DB: revierte cambios si ocurre un error durante la operación.
        db.rollback()
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se pudo actualizar la placa. Revise los datos ingresados."
        )



# ENDPOINT: @router.put("/proveedores/{proveedor_id}/desactivar")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.put("/proveedores/{proveedor_id}/desactivar")

# FUNCIÓN desactivar_proveedor: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def desactivar_proveedor(
    proveedor_id: int,
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    admin=Depends(verificar_admin)
):
    proveedor = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        db.query(ProveedorFrecuente)
        .filter(ProveedorFrecuente.id == proveedor_id)
        .first()
    )

    if not proveedor:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El proveedor no existe"
        )

    proveedor.activo = False

# COMMIT DB: confirma los cambios para guardarlos definitivamente en PostgreSQL.
    db.commit()
    db.refresh(proveedor)

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return {
        "mensaje": "Proveedor desactivado correctamente",
        "proveedor_id": proveedor.id,
        "activo": proveedor.activo
    }
