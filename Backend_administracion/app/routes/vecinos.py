"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_administracion/app/routes/vecinos.py

Descripción:
    Rutas para registrar, actualizar y desocupar residentes asociados a viviendas.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""

# IMPORTS: librerías y módulos usados por este archivo.
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime
import random
from shared.timezone import ahora_gt

from shared.database import get_db
from shared.models import Vivienda, Residente
from app.schemas.residente_schema import (
    ResidenteCreate,
    ResidenteResponse,
    CasaDesocupadaCreate,
    ResidenteUpdate,
    ResidenteEditById
)
from app.auth.dependencies import verificar_admin 

# ROUTER: agrupa endpoints relacionados para registrarlos luego en main.py.
router = APIRouter()



# FUNCIÓN generar_residente_id_unico: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def generar_residente_id_unico(db: Session):
    for _ in range(100):
        residente_id = random.randint(1000, 9999)
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        existe = db.query(Residente).filter(Residente.id == residente_id).first()
        if not existe:
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
            return residente_id
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="No se pudo generar un ID de residente único"
    )




# ENDPOINT: @router.post("/residentes", response_model=ResidenteResponse)
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.post("/residentes", response_model=ResidenteResponse)

# FUNCIÓN registrar_residente: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def registrar_residente(
    data: ResidenteCreate,
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    admin=Depends(verificar_admin)
):
    try:

# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        vivienda = db.query(Vivienda).filter(
            Vivienda.id == data.vivienda_id
        ).first()

        if not vivienda:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="La vivienda indicada no existe"
            )

        # Buscar residentes vigentes reales
        residentes_vigentes = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
            db.query(Residente)
            .filter(
                Residente.vivienda_id == data.vivienda_id,
                Residente.vigente == True,
                Residente.tipo_residente != "DESOCUPADA",
                Residente.nombre != "****"
            )
            .all()
        )

        # Si existía un marcador antiguo de casa desocupada, queda como histórico.
        marcadores_desocupada = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
            db.query(Residente)
            .filter(
                Residente.vivienda_id == data.vivienda_id,
                Residente.vigente == True,
                Residente.tipo_residente == "DESOCUPADA"
            )
            .all()
        )

        for marcador in marcadores_desocupada:
            marcador.vigente = False
            marcador.fecha_fin = ahora_gt()

        # Validaciones
        for residente_vigente in residentes_vigentes:

            # Bloquear segundo propietario
            if (
                residente_vigente.tipo_residente == "PROPIETARIO"
                and data.tipo_residente == "PROPIETARIO"
            ):
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Esta vivienda ya tiene un propietario vigente registrado"
                )

            # Bloquear segundo arrendatario
            if (
                residente_vigente.tipo_residente == "ARRENDATARIO"
                and data.tipo_residente == "ARRENDATARIO"
            ):
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Esta vivienda ya tiene un arrendatario vigente registrado"
                )

        nuevo_residente = Residente(
            id=generar_residente_id_unico(db),
            vivienda_id=data.vivienda_id,
            nombre=data.nombre,
            correo=data.correo,
            telefono=data.telefono,
            tipo_residente=data.tipo_residente,
            vigente=True
        )

        vivienda.estado = "OCUPADA"

# INSERCIÓN DB: se agrega un nuevo registro a la sesión de base de datos.
        db.add(nuevo_residente)
# COMMIT DB: confirma los cambios para guardarlos definitivamente en PostgreSQL.
        db.commit()
        db.refresh(nuevo_residente)

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return nuevo_residente

    except HTTPException:
        raise

    except Exception as e:
# ROLLBACK DB: revierte cambios si ocurre un error durante la operación.
        db.rollback()

# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se pudo registrar el residente. Revise los datos ingresados."
        )
    
    

# ENDPOINT: @router.get("/residentes")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.get("/residentes")

# FUNCIÓN listar_residentes: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def listar_residentes(
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    admin=Depends(verificar_admin)
):
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
    residentes = db.query(Residente).order_by(Residente.id.asc()).all()

    resultado = []

    for residente in residentes:
        resultado.append({
            "id": residente.id,
            "vivienda_id": residente.vivienda_id,
            "nombre": residente.nombre,
            "correo": residente.correo,
            "telefono": residente.telefono,
            "tipo_residente": residente.tipo_residente,
            "vigente": residente.vigente,
            "fecha_inicio": residente.fecha_inicio,
            "fecha_fin": residente.fecha_fin
        })

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return resultado



# ENDPOINT: @router.get("/residentes/vigentes")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.get("/residentes/vigentes")

# FUNCIÓN listar_residentes_vigentes: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def listar_residentes_vigentes(
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    admin=Depends(verificar_admin)
):
    residentes = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        db.query(Residente)
        .filter(Residente.vigente == True)
        .order_by(Residente.id.asc())
        .all()
    )

    resultado = []

    for residente in residentes:
        resultado.append({
            "id": residente.id,
            "vivienda_id": residente.vivienda_id,
            "nombre": residente.nombre,
            "correo": residente.correo,
            "telefono": residente.telefono,
            "tipo_residente": residente.tipo_residente,
            "vigente": residente.vigente,
            "fecha_inicio": residente.fecha_inicio
        })

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return resultado



# ENDPOINT: @router.get("/residentes/{residente_id}")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.get("/residentes/{residente_id}")

# FUNCIÓN obtener_residente: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def obtener_residente(
    residente_id: int,
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    admin=Depends(verificar_admin)
):
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
    residente = db.query(Residente).filter(Residente.id == residente_id).first()

    if not residente:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El residente no existe"
        )

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return {
        "id": residente.id,
        "vivienda_id": residente.vivienda_id,
        "nombre": residente.nombre,
        "correo": residente.correo,
        "telefono": residente.telefono,
        "tipo_residente": residente.tipo_residente,
        "vigente": residente.vigente,
        "fecha_inicio": residente.fecha_inicio,
        "fecha_fin": residente.fecha_fin
    }



# ENDPOINT: @router.post("/viviendas/desocupar")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.post("/viviendas/desocupar")

# FUNCIÓN marcar_casa_desocupada: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def marcar_casa_desocupada(
    data: CasaDesocupadaCreate,
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    admin=Depends(verificar_admin)
):
    try:
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        vivienda = db.query(Vivienda).filter(Vivienda.id == data.vivienda_id).first()

        if not vivienda:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="La vivienda indicada no existe"
            )

        residentes_vigentes = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
            db.query(Residente)
            .filter(
                Residente.vivienda_id == data.vivienda_id,
                Residente.vigente == True
            )
            .all()
        )

        for residente_vigente in residentes_vigentes:
            residente_vigente.vigente = False
            residente_vigente.fecha_fin = ahora_gt()

        vivienda.estado = "DESOCUPADA"

# COMMIT DB: confirma los cambios para guardarlos definitivamente en PostgreSQL.
        db.commit()
        db.refresh(vivienda)

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return {
            "mensaje": "La vivienda fue marcada como desocupada correctamente",
            "vivienda_id": vivienda.id,
            "numero_casa": vivienda.numero_casa,
            "estado_vivienda": vivienda.estado,
            "residentes_desactivados": len(residentes_vigentes)
        }

    except HTTPException:
        raise

    except Exception as e:
# ROLLBACK DB: revierte cambios si ocurre un error durante la operación.
        db.rollback()
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se pudo marcar la vivienda como desocupada. Revise los datos ingresados."
        )
        

# ENDPOINT: @router.get("/viviendas/{vivienda_id}/historial-residentes")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.get("/viviendas/{vivienda_id}/historial-residentes")

# FUNCIÓN historial_residentes_por_vivienda: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def historial_residentes_por_vivienda(
    vivienda_id: int,
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    admin=Depends(verificar_admin)
):
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
    vivienda = db.query(Vivienda).filter(Vivienda.id == vivienda_id).first()

    if not vivienda:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="La vivienda indicada no existe"
        )

    residentes = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        db.query(Residente)
        .filter(Residente.vivienda_id == vivienda_id)
        .order_by(Residente.fecha_inicio.desc())
        .all()
    )

    resultado = []

    for residente in residentes:
        resultado.append({
            "id": residente.id,
            "vivienda_id": residente.vivienda_id,
            "numero_casa": vivienda.numero_casa,
            "direccion": vivienda.direccion,
            "nombre": residente.nombre,
            "correo": residente.correo,
            "telefono": residente.telefono,
            "tipo_residente": residente.tipo_residente,
            "vigente": residente.vigente,
            "fecha_inicio": residente.fecha_inicio,
            "fecha_fin": residente.fecha_fin
        })

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return {
        "vivienda": {
            "id": vivienda.id,
            "numero_casa": vivienda.numero_casa,
            "direccion": vivienda.direccion,
            "descripcion": vivienda.descripcion,
            "estado": vivienda.estado
        },
        "historial_residentes": resultado
    }


# ENDPOINT: @router.put("/residentes/actualizar")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.put("/residentes/actualizar")

# FUNCIÓN actualizar_residente: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def actualizar_residente(
    data: ResidenteUpdate,
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    admin=Depends(verificar_admin)
):
    try:
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        vivienda = db.query(Vivienda).filter(Vivienda.id == data.vivienda_id).first()

        if not vivienda:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="La vivienda indicada no existe"
            )

        residente_vigente = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
            db.query(Residente)
            .filter(
                Residente.vivienda_id == data.vivienda_id,
                Residente.vigente == True
            )
            .first()
        )

        if residente_vigente:
            residente_vigente.vigente = False
            residente_vigente.fecha_fin = ahora_gt()

        nuevo_residente = Residente(
            id=generar_residente_id_unico(db),
            vivienda_id=data.vivienda_id,
            nombre=data.nombre,
            correo=data.correo,
            telefono=data.telefono,
            tipo_residente=data.tipo_residente,
            vigente=True
        )

        vivienda.estado = "OCUPADA"

# INSERCIÓN DB: se agrega un nuevo registro a la sesión de base de datos.
        db.add(nuevo_residente)
# COMMIT DB: confirma los cambios para guardarlos definitivamente en PostgreSQL.
        db.commit()
        db.refresh(nuevo_residente)

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return {
            "mensaje": "Residente actualizado correctamente",
            "vivienda": {
                "id": vivienda.id,
                "numero_casa": vivienda.numero_casa,
                "direccion": vivienda.direccion,
                "estado": vivienda.estado
            },
            "nuevo_residente": {
                "id": nuevo_residente.id,
                "nombre": nuevo_residente.nombre,
                "correo": nuevo_residente.correo,
                "telefono": nuevo_residente.telefono,
                "tipo_residente": nuevo_residente.tipo_residente,
                "vigente": nuevo_residente.vigente,
                "fecha_inicio": nuevo_residente.fecha_inicio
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
            detail="No se pudo actualizar el residente. Revise los datos ingresados."
        )
    


# ENDPOINT: @router.get("/viviendas/{vivienda_id}/historial-casa")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.get("/viviendas/{vivienda_id}/historial-casa")

# FUNCIÓN consultar_historial_casa: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def consultar_historial_casa(
    vivienda_id: int,
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    admin=Depends(verificar_admin)
):
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
    vivienda = db.query(Vivienda).filter(Vivienda.id == vivienda_id).first()

    if not vivienda:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="La vivienda indicada no existe"
        )

    residente_actual = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        db.query(Residente)
        .filter(
            Residente.vivienda_id == vivienda_id,
            Residente.vigente == True
        )
        .first()
    )

    historial_residentes = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        db.query(Residente)
        .filter(Residente.vivienda_id == vivienda_id)
        .order_by(Residente.fecha_inicio.desc())
        .all()
    )

    historial = []

    for residente in historial_residentes:
        historial.append({
            "id": residente.id,
            "nombre": residente.nombre,
            "correo": residente.correo,
            "telefono": residente.telefono,
            "tipo_residente": residente.tipo_residente,
            "vigente": residente.vigente,
            "fecha_inicio": residente.fecha_inicio,
            "fecha_fin": residente.fecha_fin
        })

    residente_actual_data = None

    if residente_actual:
        residente_actual_data = {
            "id": residente_actual.id,
            "nombre": residente_actual.nombre,
            "correo": residente_actual.correo,
            "telefono": residente_actual.telefono,
            "tipo_residente": residente_actual.tipo_residente,
            "vigente": residente_actual.vigente,
            "fecha_inicio": residente_actual.fecha_inicio,
            "fecha_fin": residente_actual.fecha_fin
        }

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return {
        "vivienda": {
            "id": vivienda.id,
            "numero_casa": vivienda.numero_casa,
            "direccion": vivienda.direccion,
            "descripcion": vivienda.descripcion,
            "estado": vivienda.estado,
            "created_at": vivienda.created_at
        },
        "residente_actual": residente_actual_data,
        "historial_residentes": historial
    }


# ENDPOINT: @router.put("/residentes/{residente_id}/actualizar")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.put("/residentes/{residente_id}/actualizar")

# FUNCIÓN actualizar_residente_por_id: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def actualizar_residente_por_id(
    residente_id: int,
    data: ResidenteEditById,
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    admin=Depends(verificar_admin)
):
    try:
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        residente_actual = db.query(Residente).filter(Residente.id == residente_id).first()

        if not residente_actual:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="El residente no existe"
            )

        if not residente_actual.vigente:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Este residente ya no está vigente"
            )

# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        vivienda = db.query(Vivienda).filter(Vivienda.id == residente_actual.vivienda_id).first()

        conflicto = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
            db.query(Residente)
            .filter(
                Residente.vivienda_id == residente_actual.vivienda_id,
                Residente.id != residente_actual.id,
                Residente.tipo_residente == data.tipo_residente,
                Residente.vigente == True
            )
            .first()
        )

        if conflicto:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Ya existe un {data.tipo_residente} vigente en esta vivienda"
            )

        residente_actual.vigente = False
        residente_actual.fecha_fin = ahora_gt()

        nuevo_residente = Residente(
            id=generar_residente_id_unico(db),
            vivienda_id=residente_actual.vivienda_id,
            nombre=data.nombre,
            correo=data.correo,
            telefono=data.telefono,
            tipo_residente=data.tipo_residente,
            vigente=True
        )

        if vivienda:
            vivienda.estado = "OCUPADA"

# INSERCIÓN DB: se agrega un nuevo registro a la sesión de base de datos.
        db.add(nuevo_residente)
# COMMIT DB: confirma los cambios para guardarlos definitivamente en PostgreSQL.
        db.commit()
        db.refresh(nuevo_residente)

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return {
            "mensaje": "Residente actualizado correctamente",
            "residente_anterior_id": residente_actual.id,
            "nuevo_residente": {
                "id": nuevo_residente.id,
                "vivienda_id": nuevo_residente.vivienda_id,
                "nombre": nuevo_residente.nombre,
                "correo": nuevo_residente.correo,
                "telefono": nuevo_residente.telefono,
                "tipo_residente": nuevo_residente.tipo_residente,
                "vigente": nuevo_residente.vigente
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
            detail="No se pudo actualizar el residente. Revise los datos ingresados."
        )



# ENDPOINT: @router.put("/residentes/{residente_id}/desactivar")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.put("/residentes/{residente_id}/desactivar")

# FUNCIÓN desactivar_residente_por_id: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def desactivar_residente_por_id(
    residente_id: int,
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    admin=Depends(verificar_admin)
):
    try:
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        residente = db.query(Residente).filter(Residente.id == residente_id).first()

        if not residente:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="El residente no existe"
            )

        if not residente.vigente:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Este residente ya estaba desactivado"
            )

# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        vivienda = db.query(Vivienda).filter(Vivienda.id == residente.vivienda_id).first()

        residente.vigente = False
        residente.fecha_fin = ahora_gt()

        residentes_activos_restantes = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
            db.query(Residente)
            .filter(
                Residente.vivienda_id == residente.vivienda_id,
                Residente.id != residente.id,
                Residente.vigente == True,
                Residente.tipo_residente != "DESOCUPADA"
            )
            .count()
        )

        if vivienda and residentes_activos_restantes == 0:
            vivienda.estado = "DESOCUPADA"

# COMMIT DB: confirma los cambios para guardarlos definitivamente en PostgreSQL.
        db.commit()

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return {
            "mensaje": "Residente desactivado correctamente",
            "residente_id": residente.id,
            "vivienda_id": residente.vivienda_id
        }

    except HTTPException:
        raise

    except Exception as e:
# ROLLBACK DB: revierte cambios si ocurre un error durante la operación.
        db.rollback()
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se pudo desactivar el residente. Revise los datos ingresados."
        )
