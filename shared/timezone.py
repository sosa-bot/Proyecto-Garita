"""
DOCUMENTACIÓN DEL ARCHIVO: shared/timezone.py

Descripción:
    Utilidades compartidas para manejar hora local de Guatemala.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""

# IMPORTS: librerías y módulos usados por este archivo.
from datetime import datetime
from zoneinfo import ZoneInfo

GUATEMALA_TZ = ZoneInfo("America/Guatemala")



# FUNCIÓN ahora_gt: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def ahora_gt():
    """
    Devuelve la fecha y hora actual de Guatemala sin zona horaria.

    El proyecto usa columnas TIMESTAMP sin zona horaria en PostgreSQL.
    Por eso se guarda la hora local de Guatemala como datetime naive
    para evitar diferencias de 6 horas cuando se consulta el historial.
    """
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return datetime.now(GUATEMALA_TZ).replace(tzinfo=None)



# FUNCIÓN formatear_fecha_gt: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def formatear_fecha_gt(fecha):
    """
    Convierte una fecha guardada en la base de datos a texto legible.
    Si la fecha viene vacía, devuelve None.
    """
    if not fecha:
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return None

    if getattr(fecha, "tzinfo", None):
        fecha = fecha.astimezone(GUATEMALA_TZ).replace(tzinfo=None)

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return fecha.strftime("%d/%m/%Y %H:%M:%S")
