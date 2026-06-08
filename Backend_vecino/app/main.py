"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_vecino/app/main.py

Descripción:
    Punto de entrada del backend vecino. Registra login, prerregistro, confirmación e historial.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""

# IMPORTS: librerías y módulos usados por este archivo.
from fastapi import FastAPI
from app.routes import preregistro, auth, visitas_manual
from fastapi.middleware.cors import CORSMiddleware

# APP FASTAPI: crea la aplicación principal de este backend.
app = FastAPI(title="Backend Vecino - Proyecto Garita")

# REGISTRO DE RUTA: conecta un módulo de endpoints con la aplicación principal.
app.include_router(auth.router, prefix="/vecino", tags=["Login"])
# REGISTRO DE RUTA: conecta un módulo de endpoints con la aplicación principal.
app.include_router(preregistro.router, prefix="/vecino", tags=["Preregistro"])
# REGISTRO DE RUTA: conecta un módulo de endpoints con la aplicación principal.
app.include_router(visitas_manual.router, prefix="/vecino", tags=["Visitas manuales"])

@app.get("/")

# FUNCIÓN home: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def home():
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return {"mensaje": "Backend vecino funcionando"} 

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
