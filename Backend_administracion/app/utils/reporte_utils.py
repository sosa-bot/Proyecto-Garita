"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_administracion/app/utils/reporte_utils.py

Descripción:
    Utilidades auxiliares para formatear o preparar reportes.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""


# FUNCIÓN generar_reporte_simple: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def generar_reporte_simple(data):
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return {
        "total_registros": len(data),
        "detalle": data
    }
