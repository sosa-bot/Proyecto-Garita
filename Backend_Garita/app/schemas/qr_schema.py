"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_Garita/app/schemas/qr_schema.py

Descripción:
    Esquemas para validar QR o código manual.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""

# IMPORTS: librerías y módulos usados por este archivo.
from pydantic import BaseModel, field_validator, model_validator
from typing import Optional
import re



# CLASE QRValidarRequest: define una estructura de datos, esquema, modelo o componente lógico usado por el sistema.
class QRValidarRequest(BaseModel):
    qr_codigo: str
    tipo_vehiculo: str
    placa: Optional[str] = None

    @field_validator("qr_codigo")

# FUNCIÓN validar_qr_codigo: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_qr_codigo(cls, value):
        value = value.strip().upper()

        if len(value) < 8:
            raise ValueError("El código de acceso es demasiado corto")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @field_validator("tipo_vehiculo")

# FUNCIÓN validar_tipo_vehiculo: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_tipo_vehiculo(cls, value):
        value = value.strip().upper()

        tipos_validos = ["A_PIE", "CARRO", "MOTO", "CAMION", "PANEL", "OTRO"]

        if value not in tipos_validos:
            raise ValueError("tipo_vehiculo debe ser A_PIE, CARRO, MOTO, CAMION, PANEL u OTRO")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @field_validator("placa")

# FUNCIÓN validar_placa: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_placa(cls, value):
        if value is None:
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
            return value

        value = value.strip().upper()

        if value == "":
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
            return None

        if not re.match(r"^[A-Z0-9]{5,10}$", value):
            raise ValueError("La placa debe tener entre 5 y 10 caracteres alfanuméricos")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @model_validator(mode="after")

# FUNCIÓN validar_vehiculo_y_placa: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_vehiculo_y_placa(self):
        if self.tipo_vehiculo == "A_PIE":
            if self.placa:
                raise ValueError("Si el visitante viene a pie, la placa debe ir vacía o null")

        if self.tipo_vehiculo in ["CARRO", "MOTO", "CAMION", "PANEL"]:
            if not self.placa:
                raise ValueError("Si el visitante viene en vehículo, la placa es obligatoria")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return self
