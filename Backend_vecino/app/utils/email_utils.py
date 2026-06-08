"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_vecino/app/utils/email_utils.py

Descripción:
    Utilidad para enviar correos reales al residente con QR y confirmación.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""

# IMPORTS: librerías y módulos usados por este archivo.
import smtplib
from email.message import EmailMessage
import os



# FUNCIÓN enviar_correo: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def enviar_correo(destino, asunto, mensaje, ruta_qr=None):
    email_user = os.getenv("EMAIL_USER")
    email_pass = os.getenv("EMAIL_PASS")

    if not email_user or not email_pass:
        raise ValueError("Faltan EMAIL_USER o EMAIL_PASS en las variables de entorno")

    msg = EmailMessage()
    msg["Subject"] = asunto
    msg["From"] = email_user
    msg["To"] = destino
    msg.set_content(mensaje)

    if ruta_qr and os.path.exists(ruta_qr):
        with open(ruta_qr, "rb") as f:
            msg.add_attachment(
                f.read(),
                maintype="image",
                subtype="png",
                filename="qr.png"
            )

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(email_user, email_pass)
        smtp.send_message(msg)

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return True
