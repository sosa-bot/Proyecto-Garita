"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_Garita/app/schemas/visita_schema.py

Descripción:
    Esquemas para registrar visitas manuales.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""

# IMPORTS: librerías y módulos usados por este archivo.
from pydantic import BaseModel, EmailStr, field_validator, model_validator
from typing import Optional
import re



# CLASE VisitaManualCreate: define una estructura de datos, esquema, modelo o componente lógico usado por el sistema.
class VisitaManualCreate(BaseModel):
    numero_casa: int
    residente_id: Optional[int] = None
    nombre: str
    dpi: Optional[str] = None
    pasaporte: Optional[str] = None
    telefono: str
    correo: Optional[EmailStr] = None
    tipo_vehiculo: str
    placa: Optional[str] = None

    @field_validator("residente_id")

# FUNCIÓN validar_residente_id: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_residente_id(cls, value):
        if value is None:
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
            return value
        if value <= 0:
            raise ValueError("El ID del residente debe ser mayor que 0")
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @field_validator("numero_casa")

# FUNCIÓN validar_numero_casa: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_numero_casa(cls, value):
        if value <= 0:
            raise ValueError("El número de casa debe ser mayor que 0")
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @field_validator("nombre")

# FUNCIÓN validar_nombre: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_nombre(cls, value):
        value = value.strip()

        if len(value) < 3:
            raise ValueError("El nombre debe tener al menos 3 caracteres")

        if not re.match(r"^[A-Za-zÁÉÍÓÚáéíóúñÑ ]+$", value):
            raise ValueError("El nombre solo debe contener letras y espacios")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @field_validator("dpi")

# FUNCIÓN validar_dpi: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_dpi(cls, value):
        if value is None:
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
            return value

        value = value.strip()

        if not value.isdigit():
            raise ValueError("El DPI debe contener solo números")

        if len(value) != 13:
            raise ValueError("El DPI debe tener exactamente 13 dígitos")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @field_validator("pasaporte")

# FUNCIÓN validar_pasaporte: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_pasaporte(cls, value):
        if value is None:
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
            return value

        value = value.strip().upper()

        if not re.match(r"^[A-Z0-9]{6,20}$", value):
            raise ValueError("El pasaporte debe tener letras mayúsculas y números, entre 6 y 20 caracteres")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return value

    @field_validator("telefono")

# FUNCIÓN validar_telefono: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_telefono(cls, value):
        value = value.strip()

        if not re.match(r"^\+?[0-9]{8,20}$", value):
            raise ValueError("El teléfono debe tener entre 8 y 20 dígitos y puede iniciar con +")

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

# FUNCIÓN validar_placa_formato: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_placa_formato(cls, value):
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

# FUNCIÓN validar_documento_y_vehiculo: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
    def validar_documento_y_vehiculo(self):
        if not self.dpi and not self.pasaporte:
            raise ValueError("Debe ingresar DPI o pasaporte")

        if self.dpi and self.pasaporte:
            raise ValueError("Debe ingresar solo DPI o solo pasaporte, no ambos")

        if self.tipo_vehiculo == "A_PIE":
            if self.placa:
                raise ValueError("Si el visitante viene a pie, la placa debe ir vacía o null")

        if self.tipo_vehiculo in ["CARRO", "MOTO", "CAMION", "PANEL"]:
            if not self.placa:
                raise ValueError("Si el visitante viene en vehículo, la placa es obligatoria")

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return self 
