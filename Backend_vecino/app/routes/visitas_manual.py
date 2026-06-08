"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_vecino/app/routes/visitas_manual.py

Descripción:
    Rutas relacionadas con solicitudes o autorizaciones de visitas manuales desde vecino.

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
    SolicitudVisitaManual,
    Residente,
    Vivienda,
    Visitante,
    Vehiculo,
    Visita
)
from app.schemas.visita_manual_schema import ConfirmarVisitaManualRequest
from app.auth.dependencies import verificar_usuario_vecino
from app.utils.email_utils import enviar_correo

# ROUTER: agrupa endpoints relacionados para registrarlos luego en main.py.
router = APIRouter()



# ENDPOINT: @router.put("/visitas/manual/confirmar")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.put("/visitas/manual/confirmar")

# FUNCIÓN confirmar_visita_manual: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def confirmar_visita_manual(
    data: ConfirmarVisitaManualRequest,
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    usuario=Depends(verificar_usuario_vecino)
):
    try:
        # 1. Buscar solicitud
        solicitud = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
            db.query(SolicitudVisitaManual)
            .filter(SolicitudVisitaManual.id == data.solicitud_id)
            .first()
        )

        if not solicitud:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="La solicitud de visita manual no existe"
            )

        # 2. Validar que todavía esté pendiente
        if solicitud.estado != "PENDIENTE":
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"La solicitud ya no está pendiente. Estado actual: {solicitud.estado}"
            )

        # 3. Buscar vivienda
        vivienda = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
            db.query(Vivienda)
            .filter(Vivienda.id == solicitud.vivienda_id)
            .first()
        )

        if not vivienda:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="La vivienda asociada a la solicitud no existe"
            )

        # 4. Buscar residente vigente
        residente = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
            db.query(Residente)
            .filter(
                Residente.id == solicitud.residente_id,
                Residente.vivienda_id == solicitud.vivienda_id,
                Residente.vigente == True
            )
            .first()
        )

        if not residente:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El residente asociado ya no está vigente"
            )

        # 5. Validar casa desocupada
        if residente.nombre == "****" or residente.tipo_residente == "DESOCUPADA":
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="La vivienda está desocupada. No se puede autorizar la visita."
            )

        # 6. Validar correo del residente vigente
        if not residente.correo:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El residente vigente no tiene correo registrado"
            )

        correo_residente = residente.correo.strip().lower()
        correo_confirmacion = str(data.correo_residente).strip().lower()
        nombre_confirmacion = data.nombre_residente.strip().lower()
        nombre_residente = residente.nombre.strip().lower()

        if correo_confirmacion != correo_residente or nombre_confirmacion != nombre_residente:
            try:
                enviar_correo(
                    destino=residente.correo,
                    asunto="Intento de autorización no válido - Garita Tecnológica",
                    mensaje=f"""
Se intentó responder una solicitud de visita manual con datos que no coinciden con el residente vigente.

Solicitud ID: {solicitud.id}
Visitante: {solicitud.visitante_nombre}
Vivienda: Casa #{vivienda.numero_casa}

La solicitud continuará pendiente hasta que el residente correcto la apruebe o rechace.
"""
                )
            except Exception:
                pass

# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Nombre o correo no corresponden al residente vigente. La solicitud continúa pendiente."
            )

        # 7. Validar código AUT
        codigo_enviado = data.codigo_autorizacion.strip().upper()
        codigo_guardado = solicitud.codigo_autorizacion.strip().upper()

        if codigo_enviado != codigo_guardado:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Código de autorización incorrecto"
            )

        # 8. Si el residente rechaza la visita
        if not data.autorizar:
            solicitud.estado = "RECHAZADA"
            solicitud.fecha_respuesta = ahora_gt()
            solicitud.observacion = "Solicitud rechazada por el residente."

# COMMIT DB: confirma los cambios para guardarlos definitivamente en PostgreSQL.
            db.commit()
            db.refresh(solicitud)

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
            return {
                "mensaje": "Visita rechazada correctamente. No se registró ingreso.",
                "solicitud_id": solicitud.id,
                "estado_solicitud": solicitud.estado,
                "visita_id": None,
                "ingreso_registrado": False
            }

        # 9. Si el residente autoriza, crear o reutilizar visitante
        visitante = None

        if solicitud.dpi:
            visitante = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
                db.query(Visitante)
                .filter(Visitante.dpi == solicitud.dpi)
                .first()
            )

        elif solicitud.pasaporte:
            visitante = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
                db.query(Visitante)
                .filter(Visitante.pasaporte == solicitud.pasaporte)
                .first()
            )

        if not visitante:
            visitante = Visitante(
                nombre=solicitud.visitante_nombre,
                dpi=solicitud.dpi,
                pasaporte=solicitud.pasaporte,
                telefono=solicitud.telefono,
                correo=solicitud.correo
            )

# INSERCIÓN DB: se agrega un nuevo registro a la sesión de base de datos.
            db.add(visitante)
            db.flush()

        # 10. Crear o reutilizar vehículo si aplica
        vehiculo = None

        if solicitud.tipo_vehiculo != "A_PIE" and solicitud.placa:
            placa_normalizada = solicitud.placa.strip().upper()

            vehiculo = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
                db.query(Vehiculo)
                .filter(Vehiculo.placa == placa_normalizada)
                .first()
            )

            if not vehiculo:
                vehiculo = Vehiculo(
                    placa=placa_normalizada
                )

# INSERCIÓN DB: se agrega un nuevo registro a la sesión de base de datos.
                db.add(vehiculo)
                db.flush()

        # 11. Evitar doble visita si ya se creó una por accidente
        if solicitud.visita_id:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Esta solicitud ya tiene una visita registrada"
            )

        # 12. Registrar visita real
        # Usamos solicitado_por porque fue el agente de garita quien solicitó el ingreso.
        nueva_visita = Visita(
            visitante_id=visitante.id,
            vehiculo_id=vehiculo.id if vehiculo else None,
            vivienda_id=solicitud.vivienda_id,
            residente_id=solicitud.residente_id,
            preregistro_id=None,
            tipo_ingreso="NORMAL",
            tipo_vehiculo=solicitud.tipo_vehiculo,
            estado="ACTIVO",
            fecha_ingreso=ahora_gt(),
            registrado_por=solicitud.solicitado_por
        )

# INSERCIÓN DB: se agrega un nuevo registro a la sesión de base de datos.
        db.add(nueva_visita)
        db.flush()

        # 13. Marcar solicitud como aprobada
        solicitud.estado = "APROBADA"
        solicitud.visita_id = nueva_visita.id
        solicitud.fecha_respuesta = ahora_gt()
        solicitud.observacion = "Solicitud aprobada por el residente. Visita registrada como ingreso activo."

# COMMIT DB: confirma los cambios para guardarlos definitivamente en PostgreSQL.
        db.commit()
        db.refresh(solicitud)
        db.refresh(nueva_visita)

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return {
            "mensaje": "Visita autorizada y registrada correctamente",
            "solicitud_id": solicitud.id,
            "estado_solicitud": solicitud.estado,
            "visita_id": nueva_visita.id,
            "ingreso_registrado": True,
            "visita": {
                "id": nueva_visita.id,
                "tipo_ingreso": nueva_visita.tipo_ingreso,
                "tipo_vehiculo": nueva_visita.tipo_vehiculo,
                "estado": nueva_visita.estado,
                "fecha_ingreso": nueva_visita.fecha_ingreso,
                "fecha_salida": nueva_visita.fecha_salida
            },
            "visitante": {
                "id": visitante.id,
                "nombre": visitante.nombre,
                "dpi": visitante.dpi,
                "pasaporte": visitante.pasaporte,
                "telefono": visitante.telefono,
                "correo": visitante.correo
            },
            "vehiculo": {
                "id": vehiculo.id if vehiculo else None,
                "placa": vehiculo.placa if vehiculo else None
            },
            "vivienda": {
                "id": vivienda.id,
                "numero_casa": vivienda.numero_casa,
                "direccion": vivienda.direccion
            },
            "residente": {
                "id": residente.id,
                "nombre": residente.nombre,
                "correo": residente.correo,
                "tipo_residente": residente.tipo_residente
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
            detail="No se pudo confirmar la visita manual. Revise los datos ingresados."
        )



# ENDPOINT: @router.get("/visitas/manual/solicitudes")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.get("/visitas/manual/solicitudes")

# FUNCIÓN listar_solicitudes_visita_manual: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def listar_solicitudes_visita_manual(
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    usuario=Depends(verificar_usuario_vecino)
):

    solicitudes = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        db.query(SolicitudVisitaManual)
        .order_by(SolicitudVisitaManual.fecha_solicitud.desc())
        .all()
    )

    resultado = []

    for solicitud in solicitudes:
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        vivienda = db.query(Vivienda).filter(Vivienda.id == solicitud.vivienda_id).first()
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        residente = db.query(Residente).filter(Residente.id == solicitud.residente_id).first()

        resultado.append({
            "solicitud_id": solicitud.id,
            "estado": solicitud.estado,
            "codigo_autorizacion": solicitud.codigo_autorizacion,
            "fecha_solicitud": solicitud.fecha_solicitud,
            "fecha_respuesta": solicitud.fecha_respuesta,
            "visita_id": solicitud.visita_id,
            "visitante": {
                "nombre": solicitud.visitante_nombre,
                "dpi": solicitud.dpi,
                "pasaporte": solicitud.pasaporte,
                "telefono": solicitud.telefono,
                "correo": solicitud.correo
            },
            "vehiculo": {
                "tipo_vehiculo": solicitud.tipo_vehiculo,
                "placa": solicitud.placa
            },
            "vivienda": {
                "id": vivienda.id if vivienda else None,
                "numero_casa": vivienda.numero_casa if vivienda else None,
                "direccion": vivienda.direccion if vivienda else None
            },
            "residente": {
                "id": residente.id if residente else None,
                "nombre": residente.nombre if residente else None,
                "correo": residente.correo if residente else None
            }
        })

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return resultado 
