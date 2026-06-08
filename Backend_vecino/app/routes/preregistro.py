"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_vecino/app/routes/preregistro.py

Descripción:
    Rutas para crear prerregistro, generar QR/código manual, enviar correo y confirmar con código de confirmación.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""

# IMPORTS: librerías y módulos usados por este archivo.
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from shared.timezone import ahora_gt
import secrets

from shared.database import get_db
from shared.models import Preregistro, Residente, Vivienda
from app.schemas.preregistro_schema import PreregistroCreate, ConfirmarPreregistro
from app.services.qr_service import generar_qr_imagen
from app.utils.email_utils import enviar_correo
from app.auth.dependencies import verificar_usuario_vecino

# ROUTER: agrupa endpoints relacionados para registrarlos luego en main.py.
router = APIRouter()



# ENDPOINT: @router.post("/preregistro")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.post("/preregistro")

# FUNCIÓN crear_preregistro: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def crear_preregistro(
    data: PreregistroCreate,
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    usuario=Depends(verificar_usuario_vecino)
):
    try:


        # 1. Verificar que la vivienda exista
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        vivienda = db.query(Vivienda).filter(Vivienda.id == data.vivienda_id).first()

        if not vivienda:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="La vivienda indicada no existe"
            )

        # 2. Buscar residente vigente de esa vivienda
        residente = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
            db.query(Residente)
            .filter(
                Residente.id == data.residente_id,
                Residente.vivienda_id == data.vivienda_id,
                Residente.vigente == True
            )
            .first()
        )


        if not residente:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="La vivienda no tiene residente vigente"
            )

        # 3. Validar que la vivienda no esté desocupada
        if residente.nombre == "****" or residente.tipo_residente == "DESOCUPADA":
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="La vivienda está desocupada. No se pueden generar preregistros."
            )

        # 4. Validar que el residente vigente sea propietario o arrendatario
        if residente.tipo_residente not in ["PROPIETARIO", "ARRENDATARIO"]:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El residente vigente no tiene un tipo válido para generar preregistros."
            )

        # 5. Validar que el residente tenga correo registrado
        if not residente.correo:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El residente vigente no tiene correo registrado"
            )


        # IMPORTANTE:
        # No se compara el correo del token con el correo del residente.
        # El token solo valida que quien usa esta ruta tenga rol VECINO.
        # El QR y los códigos se envían al correo real del residente vigente.

        correo_preregistro = str(data.correo).strip().lower()
        correo_residente = residente.correo.strip().lower()

        if correo_preregistro != correo_residente:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="El correo no corresponde al residente vigente de esta vivienda"
            )

        # 7. Convertir fecha
        fecha_visita_dt = datetime.strptime(data.fecha_visita, "%d/%m/%Y")

        fecha_expiracion_dt = (
            fecha_visita_dt
            + timedelta(days=1)
        ).replace(
            hour=23,
            minute=59,
            second=59
        )
        
        # 8. Generar un solo código de acceso
        # Este mismo código será:
        # - contenido del QR
        # - código manual
        # - valor usado en garita para registrar la visita
        codigo_acceso = f"VIS-{secrets.token_hex(4).upper()}"

        qr_codigo, ruta_qr = generar_qr_imagen(codigo_acceso)

        codigo_manual = codigo_acceso
        codigo_confirmacion = f"CONF-{secrets.token_hex(6).upper()}"

        # 9. Guardar preregistro en estado PENDIENTE
        nuevo_preregistro = Preregistro(
            vivienda_id=data.vivienda_id,
            residente_id=residente.id,
            visitante_nombre=data.nombre,
            dpi=data.dpi,
            pasaporte=data.pasaporte,
            telefono=data.telefono,
            correo=correo_preregistro,
            placa=data.placa,
            fecha_visita=fecha_visita_dt,
            fecha_expiracion=fecha_expiracion_dt,
            qr_codigo=qr_codigo,
            codigo_manual=codigo_manual,
            codigo_confirmacion=codigo_confirmacion,
            qr_ruta=ruta_qr,
            confirmado=False,
            usado=False,
            estado="PENDIENTE"
        )

# INSERCIÓN DB: se agrega un nuevo registro a la sesión de base de datos.
        db.add(nuevo_preregistro)
# COMMIT DB: confirma los cambios para guardarlos definitivamente en PostgreSQL.
        db.commit()
        db.refresh(nuevo_preregistro)

        # 10. Enviar correo real al residente vigente
        mensaje = f"""
Se ha generado un prerregistro de visita para su vivienda.

Datos del visitante:
Nombre: {data.nombre}
Documento: {data.dpi if data.dpi else data.pasaporte}
Teléfono: {data.telefono}
Placa: {data.placa}
Fecha de visita: {data.fecha_visita}

ID de prerregistro: {nuevo_preregistro.id}
Código de acceso: {codigo_acceso}
Código manual de acceso: {codigo_manual}

Código de confirmación: {codigo_confirmacion}

Estado actual: PENDIENTE

Para que el QR y el código manual funcionen en garita, debe confirmar este prerregistro.
Si usted no reconoce esta visita, debe cancelarlo.

Importante:
El QR y el código manual son el mismo código de acceso.
Puede presentar el QR o indicar el código manual en garita.
El acceso es de un solo uso.
Si se usa el QR, el código manual queda inválido.
Si se usa el código manual, el QR queda inválido.
"""

        enviar_correo(
            destino=correo_residente,
            asunto="Confirmación de prerregistro - Garita Tecnológica",
            mensaje=mensaje,
            ruta_qr=ruta_qr
        )

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return {
            "mensaje": "Prerregistro creado correctamente. Pendiente de confirmación.",
            "id": nuevo_preregistro.id,
            "vivienda_id": nuevo_preregistro.vivienda_id,
            "residente_id": nuevo_preregistro.residente_id,
            "qr_codigo": qr_codigo,
            "codigo_manual": codigo_manual,
            "codigo_confirmacion": codigo_confirmacion,
            "estado": nuevo_preregistro.estado,
            "confirmado": nuevo_preregistro.confirmado,
            "usado": nuevo_preregistro.usado,
            "nota": "El QR y el código manual usan el mismo código de acceso."
        }

    except HTTPException:
        raise

    except Exception as e:
# ROLLBACK DB: revierte cambios si ocurre un error durante la operación.
        db.rollback()
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se pudo crear el prerregistro. Revise los datos ingresados."
        )



# ENDPOINT: @router.put("/preregistro/confirmar")
# Este decorador expone una ruta REST en FastAPI para que el frontend o Swagger puedan consumirla.
@router.put("/preregistro/confirmar")

# FUNCIÓN confirmar_preregistro: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def confirmar_preregistro(
    data: ConfirmarPreregistro,
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    db: Session = Depends(get_db),
# DEPENDENCIA: inyecta base de datos, usuario autenticado u otra validación antes de ejecutar la función.
    usuario=Depends(verificar_usuario_vecino)
):
    try:
        # 1. Buscar preregistro
        preregistro = (
# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
            db.query(Preregistro)
            .filter(Preregistro.id == data.preregistro_id)
            .first()
        )

        if not preregistro:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="El preregistro no existe"
            )

        # 2. Verificar vivienda asociada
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
                detail="La vivienda asociada al preregistro no existe"
            )

        # 3. Buscar residente vigente asociado al preregistro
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
                detail="El residente asociado ya no está vigente. No se puede confirmar este preregistro."
            )

        # 4. Bloquear confirmación si la vivienda está desocupada
        if residente.nombre == "****" or residente.tipo_residente == "DESOCUPADA":
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="La vivienda está desocupada. No se puede confirmar el preregistro."
            )

        # 5. Bloquear si ya fue usado
        if preregistro.usado:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Este preregistro ya fue usado"
            )

        # 6. Bloquear estados no válidos
        if preregistro.estado in ["CANCELADO", "USADO", "EXPIRADO"]:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"No se puede confirmar un preregistro en estado {preregistro.estado}"
            )

        # 6.1. Bloquear confirmación duplicada
        if preregistro.confirmado and preregistro.estado == "ACTIVO":
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Este preregistro ya fue confirmado anteriormente"
            )

        # 7. Validar que el residente tenga correo
        if not residente.correo:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El residente vigente no tiene correo registrado"
            )

        correo_residente = residente.correo.strip().lower()
        correo_confirmacion = str(data.correo_residente).strip().lower()

        # 8. Validar correo que confirma
        if correo_confirmacion != correo_residente:
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="El correo no corresponde al residente vigente de esta vivienda"
            )

        # IMPORTANTE:
        # Tampoco se compara el correo del token aquí.
        # Se valida el correo enviado en el formulario contra el residente vigente.

        # 9. Validar código de confirmación
        if data.codigo_confirmacion.strip().upper() != preregistro.codigo_confirmacion.strip().upper():
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Código de confirmación incorrecto"
            )

        # 10. Confirmar o cancelar
        if data.confirmar:
            preregistro.confirmado = True
            preregistro.estado = "ACTIVO"
            mensaje = "Preregistro confirmado correctamente. El QR y código manual ya están activos."

        else:
            preregistro.confirmado = False
            preregistro.estado = "CANCELADO"
            mensaje = "Preregistro cancelado correctamente. El QR y código manual no podrán usarse."

# COMMIT DB: confirma los cambios para guardarlos definitivamente en PostgreSQL.
        db.commit()
        db.refresh(preregistro)

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return {
            "mensaje": mensaje,
            "preregistro_id": preregistro.id,
            "vivienda_id": preregistro.vivienda_id,
            "residente_id": preregistro.residente_id,
            "confirmado": preregistro.confirmado,
            "estado": preregistro.estado,
            "usado": preregistro.usado,
            "qr_codigo": preregistro.qr_codigo,
            "codigo_manual": preregistro.codigo_manual
        }

    except HTTPException:
        raise

    except Exception as e:
# ROLLBACK DB: revierte cambios si ocurre un error durante la operación.
        db.rollback()
# MANEJO DE ERROR: devuelve un error controlado al frontend o Swagger.
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se pudo confirmar el prerregistro. Revise los datos ingresados."
        )
