"""
DOCUMENTACIÓN DEL ARCHIVO: shared/database.py

Descripción:
    Conexión compartida a PostgreSQL con SQLAlchemy para los tres backends.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""

# IMPORTS: librerías y módulos usados por este archivo.
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, declarative_base
from shared.config import DATABASE_URL

engine = create_engine(DATABASE_URL)


@event.listens_for(engine, "connect")

# FUNCIÓN configurar_zona_horaria: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def configurar_zona_horaria(dbapi_connection, connection_record):
    """
    Configura cada conexión de PostgreSQL con horario de Guatemala.

    Esto ayuda a que CURRENT_TIMESTAMP y las fechas creadas por la base
    usen America/Guatemala en lugar de UTC.
    """
    cursor = dbapi_connection.cursor()
    cursor.execute("SET TIME ZONE 'America/Guatemala'")
    cursor.close()


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# FUNCIÓN get_db: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
