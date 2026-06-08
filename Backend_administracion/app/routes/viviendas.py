"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_administracion/app/routes/viviendas.py

Descripción:
    Rutas para crear, listar y modificar viviendas con número de casa único.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""

# IMPORTS: librerías y módulos usados por este archivo.
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import random
from datetime import datetime

from shared.database import get_db
from shared.models import (
    Vivienda,
    Residente,
    Preregistro,
    Visita,
    MovimientoProveedor
)
from app.schemas.vivienda_schema import ViviendaCreate, ViviendaResponse, ViviendaUpdate
from app.auth.dependencies import verificar_admin
from app.services.administrador_service import (
    generar_numero_casa_unico,
    existe_direccion_vivienda
)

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




# ENDPOINT: @router.post("/viviendas", response_model=ViviendaResponse)
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.post("/viviendas", response_model=ViviendaResponse)

# FUNCIÓN crear_vivienda: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def crear_vivienda(
    data: ViviendaCreate,
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    admin=Depends(verificar_admin)
):
    try:
        # 1. Validar que no exista otra vivienda con la misma dirección
        if existe_direccion_vivienda(db, data.direccion):
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Ya existe una vivienda registrada con esa dirección"
            )

        # 2. Generar número de casa único desde backend
        numero_casa = generar_numero_casa_unico(db)

        # 3. Crear vivienda
        nueva_vivienda = Vivienda(
            numero_casa=numero_casa,
            direccion=data.direccion.strip(),
            descripcion=data.descripcion.strip() if data.descripcion else None,
            estado="OCUPADA"
        )

# INSERCIÓN DB: se agrega un nuevo registro a la sesión de base de datos.
        db.add(nueva_vivienda)
# COMMIT DB: confirma los cambios para guardarlos definitivamente en PostgreSQL.
        db.commit()
        db.refresh(nueva_vivienda)

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return nueva_vivienda

    except HTTPException:
        raise

    except ValueError as e:
# ROLLBACK DB: revierte cambios si ocurre un error durante la operación.
        db.rollback()
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Revise los datos ingresados."
        )

    except Exception as e:
# ROLLBACK DB: revierte cambios si ocurre un error durante la operación.
        db.rollback()
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se pudo registrar la vivienda. Revise los datos ingresados."
        )



# ENDPOINT: @router.get("/viviendas")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.get("/viviendas")

# FUNCIÓN listar_viviendas: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def listar_viviendas(
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    admin=Depends(verificar_admin)
):
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
    viviendas = db.query(Vivienda).order_by(Vivienda.numero_casa.asc()).all()

    resultado = []

    for vivienda in viviendas:
        resultado.append({
            "id": vivienda.id,
            "numero_casa": vivienda.numero_casa,
            "direccion": vivienda.direccion,
            "descripcion": vivienda.descripcion,
            "estado": vivienda.estado,
            "created_at": vivienda.created_at
        })

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return resultado



# ENDPOINT: @router.get("/viviendas/{vivienda_id}")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.get("/viviendas/{vivienda_id}")

# FUNCIÓN obtener_vivienda: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def obtener_vivienda(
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
            detail="La vivienda no existe"
        )

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return {
        "id": vivienda.id,
        "numero_casa": vivienda.numero_casa,
        "direccion": vivienda.direccion,
        "descripcion": vivienda.descripcion,
        "estado": vivienda.estado,
        "created_at": vivienda.created_at
    }





# ENDPOINT: @router.put("/viviendas/{vivienda_id}")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.put("/viviendas/{vivienda_id}")

# FUNCIÓN actualizar_vivienda: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def actualizar_vivienda(
    vivienda_id: int,
    data: ViviendaUpdate,
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    admin=Depends(verificar_admin)
):
    try:
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        vivienda = db.query(Vivienda).filter(Vivienda.id == vivienda_id).first()

        if not vivienda:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="La vivienda indicada no existe"
            )

        direccion_repetida = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
            db.query(Vivienda)
            .filter(
                Vivienda.id != vivienda_id,
                Vivienda.direccion.ilike(data.direccion.strip())
            )
            .first()
        )

        if direccion_repetida:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Ya existe otra vivienda con esa dirección"
            )

        vivienda.direccion = data.direccion.strip()
        vivienda.descripcion = data.descripcion.strip() if data.descripcion else None
        vivienda.estado = data.estado

        if data.estado == "DESOCUPADA":
            residentes_activos = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
                db.query(Residente)
                .filter(
                    Residente.vivienda_id == vivienda.id,
                    Residente.vigente == True
                )
                .all()
            )

            for residente in residentes_activos:
                residente.vigente = False
                residente.fecha_fin = datetime.now()

# COMMIT DB: confirma los cambios para guardarlos definitivamente en PostgreSQL.
        db.commit()
        db.refresh(vivienda)

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return {
            "mensaje": "Vivienda actualizada correctamente",
            "id": vivienda.id,
            "numero_casa": vivienda.numero_casa,
            "direccion": vivienda.direccion,
            "descripcion": vivienda.descripcion,
            "estado": vivienda.estado
        }

    except HTTPException:
        raise

    except Exception as e:
# ROLLBACK DB: revierte cambios si ocurre un error durante la operación.
        db.rollback()
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se pudo actualizar la vivienda. Revise los datos ingresados."
        )


# ENDPOINT: @router.delete("/viviendas/{vivienda_id}")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.delete("/viviendas/{vivienda_id}")

# FUNCIÓN eliminar_vivienda: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def eliminar_vivienda(
    vivienda_id: int,
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    admin=Depends(verificar_admin)
):
    # 1. Buscar vivienda
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
    vivienda = db.query(Vivienda).filter(Vivienda.id == vivienda_id).first()

    if not vivienda:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="La vivienda no existe"
        )

    # 2. Verificar que no tenga residentes asociados
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
    tiene_residentes = db.query(Residente).filter(
        Residente.vivienda_id == vivienda_id
    ).first()

    # 3. Verificar que no tenga preregistros asociados
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
    tiene_preregistros = db.query(Preregistro).filter(
        Preregistro.vivienda_id == vivienda_id
    ).first()

    # 4. Verificar que no tenga visitas asociadas
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
    tiene_visitas = db.query(Visita).filter(
        Visita.vivienda_id == vivienda_id
    ).first()

    # 5. Verificar que no tenga movimientos de proveedores asociados
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
    tiene_movimientos_proveedores = db.query(MovimientoProveedor).filter(
        MovimientoProveedor.vivienda_id == vivienda_id
    ).first()

    # 6. Si tiene historial, no se elimina
    if (
        tiene_residentes
        or tiene_preregistros
        or tiene_visitas
        or tiene_movimientos_proveedores
    ):
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "No se puede eliminar esta vivienda porque ya tiene historial "
                "asociado. Si la casa quedó desocupada, usa la opción de marcarla como ****."
            )
        )

    # 7. Eliminar vivienda solo si no tiene historial
    try:
        db.delete(vivienda)
# COMMIT DB: confirma los cambios para guardarlos definitivamente en PostgreSQL.
        db.commit()

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return {
            "mensaje": "Vivienda eliminada correctamente",
            "vivienda_id": vivienda_id
        }

    except Exception as e:
# ROLLBACK DB: revierte cambios si ocurre un error durante la operación.
        db.rollback()
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se pudo eliminar la vivienda. Revise si tiene historial asociado."
        )
    

# ENDPOINT: @router.post("/residentes")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.post("/residentes")

# FUNCIÓN crear_residente: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def crear_residente(
    data: dict,
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    admin=Depends(verificar_admin)
):
    try:

        # Verificar vivienda
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        vivienda = db.query(Vivienda).filter(
            Vivienda.id == data["vivienda_id"]
        ).first()

        if not vivienda:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="La vivienda no existe"
            )

        # Buscar residentes vigentes
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        residentes_vigentes = db.query(Residente).filter(
            Residente.vivienda_id == data["vivienda_id"],
            Residente.vigente == True
        ).all()

        # Validaciones
        for residente_vigente in residentes_vigentes:

            if (
                residente_vigente.tipo_residente == "PROPIETARIO"
                and data["tipo_residente"] == "PROPIETARIO"
            ):
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Esta vivienda ya tiene un propietario vigente registrado"
                )

            if (
                residente_vigente.tipo_residente == "ARRENDATARIO"
                and data["tipo_residente"] == "ARRENDATARIO"
            ):
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Esta vivienda ya tiene un arrendatario vigente registrado"
                )
                
        # Crear residente
        nuevo_residente = Residente(
            id=generar_residente_id_unico(db),
            vivienda_id=data["vivienda_id"],
            nombre=data["nombre"].strip(),
            correo=data["correo"].strip().lower(),
            telefono=data["telefono"].strip(),
            tipo_residente=data["tipo_residente"],
            vigente=True
        )

# INSERCIÓN DB: se agrega un nuevo registro a la sesión de base de datos.
        db.add(nuevo_residente)
# COMMIT DB: confirma los cambios para guardarlos definitivamente en PostgreSQL.
        db.commit()
        db.refresh(nuevo_residente)

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return {
            "mensaje": "Residente registrado correctamente",
            "id": nuevo_residente.id
        }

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
    residentes = db.query(Residente).all()

    resultado = []

    for r in residentes:
        resultado.append({
            "id": r.id,
            "vivienda_id": r.vivienda_id,
            "nombre": r.nombre,
            "correo": r.correo,
            "telefono": r.telefono,
            "tipo_residente": r.tipo_residente,
            "vigente": r.vigente
        })

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return resultado
