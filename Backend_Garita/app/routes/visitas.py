"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_Garita/app/routes/visitas.py

Descripción:
    Rutas para visitas manuales sin QR y solicitudes de autorización al residente.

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
import secrets

from shared.database import get_db
from shared.models import (
    Vivienda,
    Residente,
    SolicitudVisitaManual,
    Notificacion
)
from app.schemas.visita_schema import VisitaManualCreate
from app.auth.dependencies import verificar_agente
from app.utils.email_utils import enviar_correo

# ROUTER: agrupa endpoints relacionados para registrarlos luego en main.py.
router = APIRouter()



# ENDPOINT: @router.post("/visitas/manual/solicitar")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.post("/visitas/manual/solicitar")

# FUNCIÓN solicitar_visita_manual: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def solicitar_visita_manual(
    data: VisitaManualCreate,
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    agente=Depends(verificar_agente)
):
    try:
        # 1. Buscar vivienda por numero_casa, no por vivienda_id
        vivienda = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
            db.query(Vivienda)
            .filter(Vivienda.numero_casa == data.numero_casa)
            .first()
        )

        if not vivienda:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No existe una vivienda con ese número de casa"
            )

        if vivienda.estado == "DESOCUPADA":
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="La vivienda está desocupada. No se puede solicitar visita."
            )

        # 2. Buscar residentes vigentes de esa vivienda
        residentes_vigentes = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
            db.query(Residente)
            .filter(
                Residente.vivienda_id == vivienda.id,
                Residente.vigente == True,
                Residente.nombre != "****",
                Residente.tipo_residente != "DESOCUPADA"
            )
            .all()
        )

        if not residentes_vigentes:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="La vivienda no tiene residente vigente"
            )

        residente = None

        if data.residente_id:
            residente = next((r for r in residentes_vigentes if r.id == data.residente_id), None)

            if not residente:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="El ID del residente no corresponde a esa vivienda"
                )

        elif len(residentes_vigentes) == 1:
            residente = residentes_vigentes[0]

        else:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Esta vivienda tiene más de un residente. Debe indicar el ID del residente que recibirá la visita"
            )

        if not residente.correo:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El residente vigente no tiene correo registrado"
            )

        # 3. Evitar duplicar solicitudes pendientes para el mismo visitante/casa
        solicitud_pendiente = None

        if data.dpi:
            solicitud_pendiente = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
                db.query(SolicitudVisitaManual)
                .filter(
                    SolicitudVisitaManual.vivienda_id == vivienda.id,
                    SolicitudVisitaManual.dpi == data.dpi,
                    SolicitudVisitaManual.estado == "PENDIENTE"
                )
                .first()
            )

        elif data.pasaporte:
            solicitud_pendiente = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
                db.query(SolicitudVisitaManual)
                .filter(
                    SolicitudVisitaManual.vivienda_id == vivienda.id,
                    SolicitudVisitaManual.pasaporte == data.pasaporte,
                    SolicitudVisitaManual.estado == "PENDIENTE"
                )
                .first()
            )

        if solicitud_pendiente:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Ya existe una solicitud pendiente para este visitante en esta vivienda"
            )

        # 4. Obtener ID del agente desde el token
        solicitado_por = agente.get("id") or agente.get("sub")

        if solicitado_por:
            solicitado_por = int(solicitado_por)

        # 5. Generar código de autorización
        codigo_autorizacion = f"AUT-{secrets.token_hex(6).upper()}"

        # 6. Normalizar placa
        placa_normalizada = None

        if data.placa:
            placa_normalizada = data.placa.strip().upper()

        # 7. Crear solicitud pendiente
        nueva_solicitud = SolicitudVisitaManual(
            vivienda_id=vivienda.id,
            residente_id=residente.id,
            visitante_nombre=data.nombre,
            dpi=data.dpi,
            pasaporte=data.pasaporte,
            telefono=data.telefono,
            correo=str(data.correo).strip().lower() if data.correo else None,
            tipo_vehiculo=data.tipo_vehiculo,
            placa=placa_normalizada,
            codigo_autorizacion=codigo_autorizacion,
            estado="PENDIENTE",
            visita_id=None,
            solicitado_por=solicitado_por,
            observacion="Solicitud creada desde garita. Pendiente de autorización del residente."
        )

# INSERCIÓN DB: se agrega un nuevo registro a la sesión de base de datos.
        db.add(nueva_solicitud)
        db.flush()

        # 8. Enviar correo real al residente vigente
        asunto = "Solicitud de autorización de visita - Garita Tecnológica"

        mensaje = f"""
Se ha solicitado autorización para una visita a su vivienda.

Datos del visitante:
Nombre: {data.nombre}
Documento: {data.dpi if data.dpi else data.pasaporte}
Teléfono: {data.telefono}
Correo del visitante: {str(data.correo) if data.correo else "No indicado"}

Datos del ingreso:
Tipo de vehículo: {data.tipo_vehiculo}
Placa: {placa_normalizada if placa_normalizada else "Sin placa / visita a pie"}

Datos de la vivienda:
Número de casa: {vivienda.numero_casa}
Dirección: {vivienda.direccion}

Código de autorización: {codigo_autorizacion}
ID de solicitud: {nueva_solicitud.id}

Estado actual: PENDIENTE

Si reconoce esta visita, debe autorizarla desde el sistema de vecino.
Si no reconoce esta visita, debe rechazarla.

Importante:
La visita NO ha sido registrada como ingreso todavía.
Solo se registrará el ingreso si usted autoriza esta solicitud.
Fecha y hora de solicitud: {ahora_gt().strftime("%d/%m/%Y %H:%M:%S")}
"""

        enviar_correo(
            destino=residente.correo,
            asunto=asunto,
            mensaje=mensaje
        )

        correo_enviado = True

        # 9. Guardar evidencia del correo enviado
        notificacion = Notificacion(
            visita_id=None,
            preregistro_id=None,
            correo_destino=residente.correo,
            asunto=asunto,
            mensaje=mensaje,
            enviado=correo_enviado,
            fecha_envio=ahora_gt()
        )

# INSERCIÓN DB: se agrega un nuevo registro a la sesión de base de datos.
        db.add(notificacion)

        # 10. Confirmar todo hasta el final
# COMMIT DB: confirma los cambios para guardarlos definitivamente en PostgreSQL.
        db.commit()
        db.refresh(nueva_solicitud)

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return {
            "mensaje": "Solicitud de visita manual creada correctamente. Se envió correo al residente para autorización.",
            "solicitud_id": nueva_solicitud.id,
            "estado": nueva_solicitud.estado,
            "codigo_autorizacion": nueva_solicitud.codigo_autorizacion,
            "correo_enviado": correo_enviado,
            "visitante": {
                "nombre": nueva_solicitud.visitante_nombre,
                "dpi": nueva_solicitud.dpi,
                "pasaporte": nueva_solicitud.pasaporte,
                "telefono": nueva_solicitud.telefono,
                "correo": nueva_solicitud.correo
            },
            "vehiculo": {
                "tipo_vehiculo": nueva_solicitud.tipo_vehiculo,
                "placa": nueva_solicitud.placa
            },
            "vivienda": {
                "id": vivienda.id,
                "numero_casa": vivienda.numero_casa,
                "direccion": vivienda.direccion,
                "estado": vivienda.estado
            },
            "residente": {
                "id": residente.id,
                "nombre": residente.nombre,
                "correo": residente.correo,
                "telefono": residente.telefono,
                "tipo_residente": residente.tipo_residente
            },
            "nota": "La visita todavía no está registrada como ingreso. El residente debe autorizarla en el backend vecino."
        }

    except HTTPException:
        raise

    except Exception as e:
# ROLLBACK DB: revierte cambios si ocurre un error durante la operación.
        db.rollback()
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se pudo crear la solicitud de visita manual. Revise los datos ingresados."
        )



# ENDPOINT: @router.get("/visitas/manual/solicitudes/pendientes")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.get("/visitas/manual/solicitudes/pendientes")

# FUNCIÓN listar_solicitudes_pendientes: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def listar_solicitudes_pendientes(
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    agente=Depends(verificar_agente)
):
    solicitudes = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        db.query(SolicitudVisitaManual)
        .filter(SolicitudVisitaManual.estado == "PENDIENTE")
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


# ENDPOINT: @router.get("/viviendas/{numero_casa}/residentes")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.get("/viviendas/{numero_casa}/residentes")

# FUNCIÓN listar_residentes_por_numero_casa: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def listar_residentes_por_numero_casa(
    numero_casa: int,
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    agente=Depends(verificar_agente)
):
    vivienda = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        db.query(Vivienda)
        .filter(Vivienda.numero_casa == numero_casa)
        .first()
    )

    if not vivienda:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No existe una vivienda con ese número de casa"
        )

    if vivienda.estado == "DESOCUPADA":
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return {
            "vivienda": {
                "id": vivienda.id,
                "numero_casa": vivienda.numero_casa,
                "direccion": vivienda.direccion,
                "estado": vivienda.estado
            },
            "residentes": [],
            "mensaje": "Esta vivienda está desocupada"
        }

    residentes = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        db.query(Residente)
        .filter(
            Residente.vivienda_id == vivienda.id,
            Residente.vigente == True,
            Residente.nombre != "****",
            Residente.tipo_residente != "DESOCUPADA"
        )
        .order_by(Residente.tipo_residente.desc(), Residente.nombre.asc())
        .all()
    )

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return {
        "vivienda": {
            "id": vivienda.id,
            "numero_casa": vivienda.numero_casa,
            "direccion": vivienda.direccion,
            "estado": vivienda.estado
        },
        "residentes": [
            {
                "id": residente.id,
                "nombre": residente.nombre,
                "correo": residente.correo,
                "telefono": residente.telefono,
                "tipo_residente": residente.tipo_residente
            }
            for residente in residentes
        ]
    }
