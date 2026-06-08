"""
DOCUMENTACIÓN DEL ARCHIVO: shared/models.py

Descripción:
    Modelos SQLAlchemy que representan las tablas reales de PostgreSQL.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""

# IMPORTS: librerías y módulos usados por este archivo.
from sqlalchemy import Column, Integer, String, Boolean, TIMESTAMP, ForeignKey, Text, text
from shared.database import Base


# =========================================================
# 1. USUARIOS
# ADMIN, AGENTE, VECINO
# =========================================================

# CLASE Usuario: define una estructura de datos, esquema, modelo o componente lógico usado por el sistema.
class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    correo = Column(String(100), unique=True, nullable=False)
    password = Column(Text, nullable=False)
    rol = Column(String(20), nullable=False)
    activo = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))


# =========================================================
# 2. VIVIENDAS
# Casa o dirección dentro de la residencia
# =========================================================

# CLASE Vivienda: define una estructura de datos, esquema, modelo o componente lógico usado por el sistema.
class Vivienda(Base):
    __tablename__ = "viviendas"

    id = Column(Integer, primary_key=True, index=True)

    numero_casa = Column(Integer, unique=True, nullable=True)
    direccion = Column(String(150), nullable=False)
    descripcion = Column(Text, nullable=True)

    estado = Column(String(20), default="OCUPADA")

    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))


# =========================================================
# 3. RESIDENTES
# Maneja residente actual e historial
# =========================================================

# CLASE Residente: define una estructura de datos, esquema, modelo o componente lógico usado por el sistema.
class Residente(Base):
    __tablename__ = "residentes"

    id = Column(Integer, primary_key=True, index=True)

    vivienda_id = Column(Integer, ForeignKey("viviendas.id"), nullable=False)

    nombre = Column(String(100), nullable=False)
    correo = Column(String(100), nullable=True)
    telefono = Column(String(20), nullable=True)

    tipo_residente = Column(String(20), nullable=False)
    vigente = Column(Boolean, default=True)

    fecha_inicio = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    fecha_fin = Column(TIMESTAMP, nullable=True)

    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))


# =========================================================
# 4. VISITANTES
# Persona que ingresa a la residencia
# Puede tener DPI o pasaporte
# =========================================================

# CLASE Visitante: define una estructura de datos, esquema, modelo o componente lógico usado por el sistema.
class Visitante(Base):
    __tablename__ = "visitantes"

    id = Column(Integer, primary_key=True, index=True)

    nombre = Column(String(100), nullable=False)

    dpi = Column(String(13), nullable=True)
    pasaporte = Column(String(20), nullable=True)

    telefono = Column(String(20), nullable=True)
    correo = Column(String(100), nullable=True)

    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))


# =========================================================
# 5. VEHICULOS
# Vehículos normales de visitantes
# =========================================================

# CLASE Vehiculo: define una estructura de datos, esquema, modelo o componente lógico usado por el sistema.
class Vehiculo(Base):
    __tablename__ = "vehiculos"

    id = Column(Integer, primary_key=True, index=True)

    placa = Column(String(20), unique=True, nullable=False)

    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))


# =========================================================
# 6. PREREGISTROS
# Generados por el residente vigente
# QR y código manual son de un solo uso
# =========================================================

# CLASE Preregistro: define una estructura de datos, esquema, modelo o componente lógico usado por el sistema.
class Preregistro(Base):
    __tablename__ = "preregistros"

    id = Column(Integer, primary_key=True, index=True)

    vivienda_id = Column(Integer, ForeignKey("viviendas.id"), nullable=False)
    residente_id = Column(Integer, ForeignKey("residentes.id"), nullable=False)

    visitante_nombre = Column(String(100), nullable=False)

    dpi = Column(String(13), nullable=True)
    pasaporte = Column(String(20), nullable=True)

    telefono = Column(String(20), nullable=True)
    correo = Column(String(100), nullable=True)
    placa = Column(String(20), nullable=True)

    fecha_visita = Column(TIMESTAMP, nullable=False)
    fecha_expiracion = Column(TIMESTAMP, nullable=False)

    qr_codigo = Column(Text, unique=True, nullable=False)
    codigo_manual = Column(String(30), unique=True, nullable=False)
    codigo_confirmacion = Column(String(60), unique=True, nullable=False)

    qr_ruta = Column(Text, nullable=True)

    confirmado = Column(Boolean, default=False)
    usado = Column(Boolean, default=False)

    estado = Column(String(20), default="PENDIENTE")

    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))


# =========================================================
# 7. VISITAS
# Ingreso normal o por QR/código
# =========================================================

# CLASE Visita: define una estructura de datos, esquema, modelo o componente lógico usado por el sistema.
class Visita(Base):
    __tablename__ = "visitas"

    id = Column(Integer, primary_key=True, index=True)

    visitante_id = Column(Integer, ForeignKey("visitantes.id"), nullable=True)
    vehiculo_id = Column(Integer, ForeignKey("vehiculos.id"), nullable=True)

    vivienda_id = Column(Integer, ForeignKey("viviendas.id"), nullable=False)
    residente_id = Column(Integer, ForeignKey("residentes.id"), nullable=True)

    preregistro_id = Column(Integer, ForeignKey("preregistros.id"), nullable=True)

    tipo_ingreso = Column(String(20), nullable=False)
    tipo_vehiculo = Column(String(20), nullable=True)
    estado = Column(String(20), default="ACTIVO")

    fecha_ingreso = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    fecha_salida = Column(TIMESTAMP, nullable=True)

    registrado_por = Column(Integer, ForeignKey("usuarios.id"), nullable=True)

    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))


# =========================================================
# 8. NOTIFICACIONES
# Guarda evidencia del correo enviado
# =========================================================

# CLASE Notificacion: define una estructura de datos, esquema, modelo o componente lógico usado por el sistema.
class Notificacion(Base):
    __tablename__ = "notificaciones"

    id = Column(Integer, primary_key=True, index=True)

    visita_id = Column(Integer, ForeignKey("visitas.id"), nullable=True)
    preregistro_id = Column(Integer, ForeignKey("preregistros.id"), nullable=True)

    correo_destino = Column(String(100), nullable=True)
    asunto = Column(String(200), nullable=True)
    mensaje = Column(Text, nullable=True)

    enviado = Column(Boolean, default=False)
    fecha_envio = Column(TIMESTAMP, nullable=True)

    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))


# =========================================================
# 9. SOLICITUDES DE VISITA MANUAL
# Visitas sin prerregistro que deben ser aprobadas por residente
# =========================================================

# CLASE SolicitudVisitaManual: define una estructura de datos, esquema, modelo o componente lógico usado por el sistema.
class SolicitudVisitaManual(Base):
    __tablename__ = "solicitudes_visita_manual"

    id = Column(Integer, primary_key=True, index=True)

    vivienda_id = Column(Integer, ForeignKey("viviendas.id"), nullable=False)
    residente_id = Column(Integer, ForeignKey("residentes.id"), nullable=False)

    visitante_nombre = Column(String(100), nullable=False)

    dpi = Column(String(13), nullable=True)
    pasaporte = Column(String(20), nullable=True)

    telefono = Column(String(20), nullable=True)
    correo = Column(String(100), nullable=True)

    tipo_vehiculo = Column(String(20), nullable=False)
    placa = Column(String(20), nullable=True)

    codigo_autorizacion = Column(String(60), unique=True, nullable=False)

    estado = Column(String(20), default="PENDIENTE")

    visita_id = Column(Integer, ForeignKey("visitas.id"), nullable=True)

    solicitado_por = Column(Integer, ForeignKey("usuarios.id"), nullable=True)

    fecha_solicitud = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    fecha_respuesta = Column(TIMESTAMP, nullable=True)

    observacion = Column(Text, nullable=True)


# =========================================================
# 10. PROVEEDORES FRECUENTES
# Ejemplo: camiones, repartidores, servicios frecuentes
# =========================================================

# CLASE ProveedorFrecuente: define una estructura de datos, esquema, modelo o componente lógico usado por el sistema.
class ProveedorFrecuente(Base):
    __tablename__ = "proveedores_frecuentes"

    id = Column(Integer, primary_key=True, index=True)

    nombre = Column(String(100), nullable=False)
    empresa = Column(String(100), nullable=True)
    tipo_servicio = Column(String(100), nullable=True)

    codigo_unico = Column(String(30), unique=True, nullable=False)
    placa_actual = Column(String(20), nullable=True)

    activo = Column(Boolean, default=True)

    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))


# =========================================================
# 11. HISTORIAL DE PLACAS DE PROVEEDORES
# Si cambia la placa, se guarda la anterior
# =========================================================

# CLASE ProveedorPlacaHistorial: define una estructura de datos, esquema, modelo o componente lógico usado por el sistema.
class ProveedorPlacaHistorial(Base):
    __tablename__ = "proveedor_placas_historial"

    id = Column(Integer, primary_key=True, index=True)

    proveedor_id = Column(Integer, ForeignKey("proveedores_frecuentes.id"), nullable=False)

    placa = Column(String(20), nullable=False)

    fecha_inicio = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    fecha_fin = Column(TIMESTAMP, nullable=True)

    vigente = Column(Boolean, default=True)


# =========================================================
# 12. MOVIMIENTOS DE PROVEEDORES
# Entradas y salidas de proveedores frecuentes
# =========================================================

# CLASE MovimientoProveedor: define una estructura de datos, esquema, modelo o componente lógico usado por el sistema.
class MovimientoProveedor(Base):
    __tablename__ = "movimientos_proveedores"

    id = Column(Integer, primary_key=True, index=True)

    proveedor_id = Column(Integer, ForeignKey("proveedores_frecuentes.id"), nullable=False)

    vivienda_id = Column(Integer, ForeignKey("viviendas.id"), nullable=True)

    placa = Column(String(20), nullable=False)

    fecha_ingreso = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    fecha_salida = Column(TIMESTAMP, nullable=True)

    estado = Column(String(20), default="ACTIVO")

    registrado_por = Column(Integer, ForeignKey("usuarios.id"), nullable=True)

    observacion = Column(Text, nullable=True)
