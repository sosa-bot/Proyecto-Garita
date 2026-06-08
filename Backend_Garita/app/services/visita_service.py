"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_Garita/app/services/visita_service.py

Descripción:
    Servicios reutilizables para crear visitas, registrar salidas y consultar información relacionada.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""


# FUNCIÓN crear_visita: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def crear_visita(visita):
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return {
        "mensaje": "Visita registrada correctamente",
        "visita": visita.dict()
    }
