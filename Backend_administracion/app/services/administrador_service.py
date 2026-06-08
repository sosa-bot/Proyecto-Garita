"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_administracion/app/services/administrador_service.py

Descripción:
    Servicios reutilizables de administración, como generación de números o códigos únicos.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""

# IMPORTS: librerías y módulos usados por este archivo.
import random
import re
from sqlalchemy.orm import Session

from shared.models import Usuario, Vivienda
from app.auth.security import hash_password



# FUNCIÓN crear_usuario: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def crear_usuario(db: Session, data):
    """
    Crea un usuario del sistema.
    Se usa para ADMIN, AGENTE o VECINO si en algún punto necesitas crear usuarios con login.
    """

    nuevo = Usuario(
        nombre=data.nombre.strip(),
        correo=str(data.correo).strip().lower(),
        password=hash_password(data.password),
        rol=data.rol,
        activo=True
    )

# INSERCIÓN DB: se agrega un nuevo registro a la sesión de base de datos.
    db.add(nuevo)
# COMMIT DB: confirma los cambios para guardarlos definitivamente en PostgreSQL.
    db.commit()
    db.refresh(nuevo)

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return nuevo



# FUNCIÓN generar_numero_casa_unico: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def generar_numero_casa_unico(db: Session):
    """
    Genera un número de casa aleatorio y verifica que no exista.
    Rango usado: 1000 a 9999.
    """

    for _ in range(100):
        numero = random.randint(1000, 9999)

# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
        existe = db.query(Vivienda).filter(
            Vivienda.numero_casa == numero
        ).first()

        if not existe:
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
            return numero

    raise ValueError("No se pudo generar un número de casa único")



# FUNCIÓN normalizar_direccion: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def normalizar_direccion(direccion: str):
    """
    Normaliza una dirección para comparar duplicados.

    Ejemplo:
    '  Sector   A  Casa  10  ' -> 'sector a casa 10'
    """

    if not direccion:
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
        return ""

    direccion = direccion.strip().lower()
    direccion = re.sub(r"\s+", " ", direccion)

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return direccion



# FUNCIÓN existe_direccion_vivienda: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def existe_direccion_vivienda(db: Session, direccion: str):
    """
    Verifica si ya existe una vivienda con la misma dirección.

    La comparación ignora:
    - mayúsculas
    - minúsculas
    - espacios al inicio/final
    - espacios dobles o triples entre palabras
    """

    direccion_normalizada = normalizar_direccion(direccion)

# CONSULTA DB: se consulta PostgreSQL mediante SQLAlchemy.
    viviendas = db.query(Vivienda).all()

    for vivienda in viviendas:
        if normalizar_direccion(vivienda.direccion) == direccion_normalizada:
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
            return True

# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return False
