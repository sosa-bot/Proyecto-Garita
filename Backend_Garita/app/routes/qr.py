"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_Garita/app/routes/qr.py

Descripción:
    Rutas para validar QR o código manual, registrar entrada real y marcar el prerregistro como usado.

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
from sqlalchemy import or_

from shared.database import get_db
from shared.models import (
    Preregistro,
    Visitante,
    Vehiculo,
    Visita,
    Residente,
    Vivienda,
    Notificacion
)

from app.schemas.qr_schema import QRValidarRequest
from app.auth.dependencies import verificar_agente
from app.utils.email_utils import enviar_correo

# ROUTER: agrupa endpoints relacionados para registrarlos luego en main.py.
router = APIRouter()



# ENDPOINT: @router.post("/qr/validar")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.post("/qr/validar")

# FUNCIÓN validar_qr_y_registrar_visita: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def validar_qr_y_registrar_visita(
    data: QRValidarRequest,
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    agente=Depends(verificar_agente)
):
    try:
        # 1. Código de acceso.
        # Puede venir de QR escaneado o escrito manualmente.
        codigo_acceso = data.qr_codigo.strip().upper()

        # 2. Tipo de vehículo confirmado en garita.
        tipo_vehiculo = data.tipo_vehiculo.strip().upper()

        placa_normalizada = None

        if data.placa:
            placa_normalizada = data.placa.strip().upper()

        # 3. Buscar preregistro por QR o código manual.
        # Ahora ambos pueden ser el mismo VIS-...
        preregistro = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
            db.query(Preregistro)
            .filter(
                or_(
                    Preregistro.qr_codigo == codigo_acceso,
                    Preregistro.codigo_manual == codigo_acceso
                )
            )
            .first()
        )

        if not preregistro:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Código de acceso no encontrado"
            )

        # 4. Validaciones del preregistro
        if preregistro.usado:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Este código de acceso ya fue usado"
            )

        if not preregistro.confirmado:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Este preregistro todavía no ha sido confirmado por el residente"
            )

        if preregistro.estado != "ACTIVO":
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"El preregistro no está activo. Estado actual: {preregistro.estado}"
            )

        fecha_actual = ahora_gt()
        fecha_actual = fecha_actual.replace(tzinfo=None)

        print("============")
        print("fecha_actual:", fecha_actual)
        print("fecha_expiracion:", preregistro.fecha_expiracion)
        print("estado:", preregistro.estado)
        print("confirmado:", preregistro.confirmado)
        print("usado:", preregistro.usado)
        print("============")

        print("TIPO fecha_actual:", type(fecha_actual))
        print("TIPO fecha_expiracion:", type(preregistro.fecha_expiracion))

        print("TZ fecha_actual:", fecha_actual.tzinfo)

        if preregistro.fecha_expiracion:
            print("TZ fecha_expiracion:", preregistro.fecha_expiracion.tzinfo)

        if preregistro.fecha_expiracion < fecha_actual:
            preregistro.estado = "EXPIRADO"
# COMMIT DB: confirma los cambios para guardarlos definitivamente en PostgreSQL.
            db.commit()

# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El código de acceso está expirado"
            )

        # 5. Buscar residente vigente
        residente = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
            db.query(Residente)
            .filter(
                Residente.id == preregistro.residente_id,
                Residente.vivienda_id == preregistro.vivienda_id,
                Residente.vigente == True
            )
            .first()
        )

        if not residente:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El residente asociado al preregistro ya no está vigente"
            )

        if residente.nombre == "****" or residente.tipo_residente == "DESOCUPADA":
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="La vivienda está desocupada. No se puede registrar la visita."
            )

        if not residente.correo:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El residente vigente no tiene correo registrado"
            )

        # 6. Buscar vivienda
        vivienda = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
            db.query(Vivienda)
            .filter(Vivienda.id == preregistro.vivienda_id)
            .first()
        )

        if not vivienda:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="La vivienda asociada no existe"
            )

        # 7. Crear o reutilizar visitante
        visitante = None

        if preregistro.dpi:
            visitante = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
                db.query(Visitante)
                .filter(Visitante.dpi == preregistro.dpi)
                .first()
            )

        elif preregistro.pasaporte:
            visitante = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
                db.query(Visitante)
                .filter(Visitante.pasaporte == preregistro.pasaporte)
                .first()
            )

        if not visitante:
            visitante = Visitante(
                nombre=preregistro.visitante_nombre,
                dpi=preregistro.dpi,
                pasaporte=preregistro.pasaporte,
                telefono=preregistro.telefono,
                correo=preregistro.correo
            )

# INSERCIÓN DB: se agrega un nuevo registro a la sesión de base de datos.
            db.add(visitante)
            db.flush()

        # 8. Crear o reutilizar vehículo según cómo llegó realmente
        vehiculo = None

        if tipo_vehiculo != "A_PIE" and placa_normalizada:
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

        # 9. Evitar que el mismo preregistro cree dos visitas
        visita_existente = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
            db.query(Visita)
            .filter(Visita.preregistro_id == preregistro.id)
            .first()
        )

        if visita_existente:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Este preregistro ya tiene una visita registrada"
            )

        # 10. Obtener ID del agente desde el token
        registrado_por = agente.get("id") or agente.get("sub")

        if registrado_por:
            registrado_por = int(registrado_por)

        # 11. Registrar visita real
        nueva_visita = Visita(
            visitante_id=visitante.id,
            vehiculo_id=vehiculo.id if vehiculo else None,
            vivienda_id=preregistro.vivienda_id,
            residente_id=preregistro.residente_id,
            preregistro_id=preregistro.id,
            tipo_ingreso="QR",
            tipo_vehiculo=tipo_vehiculo,
            estado="ACTIVO",
            fecha_ingreso=ahora_gt(),
            registrado_por=registrado_por
        )

# INSERCIÓN DB: se agrega un nuevo registro a la sesión de base de datos.
        db.add(nueva_visita)
        db.flush()

        # 12. Marcar código como usado
        preregistro.usado = True
        preregistro.estado = "USADO"

        # 13. Enviar correo real al residente
        asunto = "Visita ingresó con código de acceso - Garita Tecnológica"

        mensaje = f"""
Se ha registrado el ingreso de una visita con código de acceso.

Datos del visitante:
Nombre: {preregistro.visitante_nombre}
Documento: {preregistro.dpi if preregistro.dpi else preregistro.pasaporte}
Teléfono: {preregistro.telefono}
Correo: {preregistro.correo if preregistro.correo else "No indicado"}

Datos del ingreso:
Tipo de ingreso: QR / Código manual
Código usado: {codigo_acceso}
Tipo de vehículo: {tipo_vehiculo}
Placa: {placa_normalizada if placa_normalizada else "Sin placa / visita a pie"}

Datos de la vivienda:
Número de casa: {vivienda.numero_casa}
Dirección: {vivienda.direccion}

Fecha y hora de ingreso: {ahora_gt().strftime("%d/%m/%Y %H:%M:%S")}

Este código de acceso ya fue marcado como usado y no podrá utilizarse nuevamente.
"""

        correo_enviado = False

        enviar_correo(
            destino=residente.correo,
            asunto=asunto,
            mensaje=mensaje
        )

        correo_enviado = True

        # 14. Guardar notificación
        notificacion = Notificacion(
            visita_id=nueva_visita.id,
            preregistro_id=preregistro.id,
            correo_destino=residente.correo,
            asunto=asunto,
            mensaje=mensaje,
            enviado=correo_enviado,
            fecha_envio=ahora_gt()
        )

# INSERCIÓN DB: se agrega un nuevo registro a la sesión de base de datos.
        db.add(notificacion)

# COMMIT DB: confirma los cambios para guardarlos definitivamente en PostgreSQL.
        db.commit()
        db.refresh(nueva_visita)

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return {
            "mensaje": "Código de acceso validado y visita registrada correctamente",
            "visita_id": nueva_visita.id,
            "preregistro_id": preregistro.id,
            "codigo_usado": codigo_acceso,
            "qr_codigo": preregistro.qr_codigo,
            "codigo_manual": preregistro.codigo_manual,
            "tipo_ingreso": nueva_visita.tipo_ingreso,
            "tipo_vehiculo": nueva_visita.tipo_vehiculo,
            "estado_visita": nueva_visita.estado,
            "estado_preregistro": preregistro.estado,
            "acceso_usado": preregistro.usado,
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
            },
            "correo_enviado": correo_enviado
        }

    except HTTPException:
        raise

    except Exception as e:
# ROLLBACK DB: revierte cambios si ocurre un error durante la operación.
        db.rollback()
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se pudo validar el código de acceso. Revise los datos ingresados."
        )
