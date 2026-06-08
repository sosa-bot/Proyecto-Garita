"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_vecino/app/services/qr_service.py

Descripción:
    Servicio para generar códigos QR reales y código manual de acceso.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""

# IMPORTS: librerías y módulos usados por este archivo.
import os
import qrcode

QR_DIR = "qrs"



# FUNCIÓN generar_qr_imagen: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def generar_qr_imagen(codigo_acceso: str):
    """
    Genera una imagen QR usando el mismo código de acceso manual.

    Ejemplo:
    codigo_acceso = VIS-82FAEDCD

    Entonces:
    - El QR contiene VIS-82FAEDCD
    - El código manual también es VIS-82FAEDCD
    - Garita puede validar el mismo código en /garita/qr/validar
    """

    os.makedirs(QR_DIR, exist_ok=True)

    nombre_archivo = f"qr_{codigo_acceso}.png"
    ruta_qr = os.path.join(QR_DIR, nombre_archivo)

    img = qrcode.make(codigo_acceso)
    img.save(ruta_qr)

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return codigo_acceso, ruta_qr
