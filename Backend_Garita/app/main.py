"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_Garita/app/main.py

Descripción:
    Punto de entrada del backend de garita. Registra login, validación QR, visitas manuales, salidas, placas y proveedores.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""

# IMPORTS: librerías y módulos usados por este archivo.
from fastapi import FastAPI
from app.routes import visitas, salidas, qr, auth, proveedores, placas
from fastapi.middleware.cors import CORSMiddleware

# APP FASTAPI: crea la aplicación principal de este backend.
app = FastAPI(title="Backend Garita - Proyecto Garita")

# REGISTRO DE RUTA: conecta un módulo de endpoints con la aplicación principal.
app.include_router(auth.router, prefix="/garita", tags=["Login"])
# REGISTRO DE RUTA: conecta un módulo de endpoints con la aplicación principal.
app.include_router(visitas.router, prefix="/garita", tags=["Visitas"])
# REGISTRO DE RUTA: conecta un módulo de endpoints con la aplicación principal.
app.include_router(salidas.router, prefix="/garita", tags=["Salidas"])
# REGISTRO DE RUTA: conecta un módulo de endpoints con la aplicación principal.
app.include_router(qr.router, prefix="/garita", tags=["QR"])
# REGISTRO DE RUTA: conecta un módulo de endpoints con la aplicación principal.
app.include_router(proveedores.router, prefix="/garita", tags=["Proveedores"])
# REGISTRO DE RUTA: conecta un módulo de endpoints con la aplicación principal.
app.include_router(placas.router, prefix="/garita", tags=["Placas"])


@app.get("/")

# FUNCIÓN home: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def home():
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return {"mensaje": "Backend garita funcionando"}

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
