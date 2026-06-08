"""
DOCUMENTACIÓN DEL ARCHIVO: Backend_administracion/app/main.py

Descripción:
    Punto de entrada del backend de administración. Registra rutas de login, usuarios, residentes, viviendas, proveedores y reportes.

Notas importantes:
    - Este archivo forma parte del Proyecto Garita.
    - Los comentarios fueron agregados para explicar la finalidad de cada bloque.
    - No se debe colocar información sensible real dentro del código fuente.
"""

# IMPORTS: librerías y módulos usados por este archivo.
from fastapi import FastAPI
from app.routes import auth, usuarios, vecinos, viviendas, proveedores, reportes
from fastapi.middleware.cors import CORSMiddleware

# APP FASTAPI: crea la aplicación principal de este backend.
app = FastAPI(
    title="Backend Administración - Proyecto Garita",
    description="API de administración para gestionar usuarios, residentes, viviendas, proveedores y reportes.",
    version="1.0.0"
)

# REGISTRO DE RUTA: conecta un módulo de endpoints con la aplicación principal.
app.include_router(auth.router, prefix="/administracion", tags=["Login"])
# REGISTRO DE RUTA: conecta un módulo de endpoints con la aplicación principal.
app.include_router(usuarios.router, prefix="/administracion", tags=["Usuarios"])
# REGISTRO DE RUTA: conecta un módulo de endpoints con la aplicación principal.
app.include_router(vecinos.router, prefix="/administracion", tags=["Residentes"])
# REGISTRO DE RUTA: conecta un módulo de endpoints con la aplicación principal.
app.include_router(viviendas.router, prefix="/administracion", tags=["Viviendas"])
# REGISTRO DE RUTA: conecta un módulo de endpoints con la aplicación principal.
app.include_router(proveedores.router, prefix="/administracion", tags=["Proveedores"])
# REGISTRO DE RUTA: conecta un módulo de endpoints con la aplicación principal.
app.include_router(reportes.router, prefix="/administracion", tags=["Reportes"])


@app.get("/")

# FUNCIÓN home: contiene lógica reutilizable para validar, procesar, consultar o responder datos.
def home():
# RESPUESTA: datos que el endpoint o función entrega al solicitante.
    return {
        "mensaje": "Backend de administración funcionando",
        "servicio": "Proyecto Garita - Administración",
        "version": "1.0.0"
    }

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
