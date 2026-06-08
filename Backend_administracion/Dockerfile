# DOCUMENTACIÓN DEL ARCHIVO: Backend_administracion/Dockerfile
#
# Descripción:
# Dockerfile que construye la imagen del servicio correspondiente.
#
# Este archivo fue comentado para facilitar la presentación y comprensión del proyecto.

# FROM: imagen base de Python usada para construir el contenedor.
FROM python:3.11

# WORKDIR: carpeta interna donde se ejecutará la aplicación dentro del contenedor.
WORKDIR /app

# COPY: copia archivos del proyecto hacia la imagen Docker.
COPY Backend_administracion/requirements.txt .
# RUN: instala dependencias o ejecuta comandos durante la construcción de la imagen.
RUN pip install --no-cache-dir -r requirements.txt

# COPY: copia archivos del proyecto hacia la imagen Docker.
COPY Backend_administracion /app
# COPY: copia archivos del proyecto hacia la imagen Docker.
COPY shared /app/shared

ENV PYTHONPATH=/app

# CMD: comando final para arrancar el backend con Uvicorn.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8003"]
