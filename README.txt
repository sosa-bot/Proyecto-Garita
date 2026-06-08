PROYECTO GARITA - CONTROL DE INGRESO RESIDENCIAL

Este proyecto consiste en un sistema web para el control de ingreso a una residencia. 
El sistema permite administrar viviendas, residentes, visitantes, proveedores, prerregistros, códigos QR, visitas manuales, salidas e historial de accesos.

El proyecto está dividido en tres backends principales y un frontend:

- Backend Administración: gestiona viviendas, residentes, proveedores, usuarios e historial.
- Backend Vecino: permite generar prerregistros, confirmar códigos y aprobar/rechazar solicitudes manuales.
- Backend Garita: permite validar QR, registrar visitas manuales, registrar salidas y buscar placas.
- Frontend React: contiene los paneles visuales para administración, vecino y garita.

------------------------------------------------------------
TECNOLOGÍAS UTILIZADAS
------------------------------------------------------------

Backend:
- Python 3.11
- FastAPI
- SQLAlchemy
- PostgreSQL
- JWT para autenticación
- Passlib + bcrypt para contraseñas
- Pydantic para validaciones
- QRCode y Pillow para generación de QR
- SMTP Gmail para envío de correos

Frontend:
- React
- Vite
- JavaScript
- CSS
- React Icons
- React Router DOM
- pnpm

Contenedores:
- Docker
- Docker Compose
- PostgreSQL 16 Alpine

------------------------------------------------------------
ESTRUCTURA GENERAL DEL PROYECTO
------------------------------------------------------------

PROYECTO_GARITA_FINAL/
├── Backend_administracion/
├── Backend_Garita/
├── Backend_vecino/
├── db/
│   └── init.sql
├── frontend/
├── shared/
│   ├── config.py
│   ├── database.py
│   ├── models.py
│   └── timezone.py
├── docker-compose.yml
├── .env
└── README_DOCUMENTADO.txt

------------------------------------------------------------
DESCRIPCIÓN DE CARPETAS
------------------------------------------------------------
Se trabajó con 3 backends separados para dividir mejor las responsabilidades del sistema según cada rol: 
Administración, Vecino y Garita. Esto permite que cada módulo tenga sus propias funciones, rutas y permisos,
evitando que un usuario acceda a opciones que no le corresponden. Además, facilita el mantenimiento, las pruebas
y la organización del proyecto, ya que cada backend se encarga únicamente de su área específica.

Backend_administracion/
Contiene el backend del administrador. Desde este módulo se gestionan viviendas, residentes, proveedores, usuarios, reportes e historial general de visitas.

Backend_Garita/
Contiene el backend del agente de garita. Desde este módulo se validan códigos QR, se registran visitas manuales, se registran salidas y se consultan placas.

Backend_vecino/
Contiene el backend del vecino. Desde este módulo se crean prerregistros, se confirman códigos de acceso y se gestionan solicitudes manuales pendientes.

shared/
Contiene archivos compartidos por los tres backends:
- config.py: variables de configuración.
- database.py: conexión a PostgreSQL.
- models.py: modelos SQLAlchemy.
- timezone.py: manejo de horario de Guatemala.

db/
Contiene el archivo init.sql, encargado de crear las tablas principales de la base de datos.

frontend/
Contiene la interfaz visual del sistema hecha con React y Vite.

------------------------------------------------------------
VARIABLES DE ENTORNO
------------------------------------------------------------

El archivo .env no se incluye por seguridad. Debe crearse manualmente en la raíz del proyecto.

Ejemplo:

DATABASE_URL=postgresql://postgres:TU_PASSWORD@db:5432/garita_db
SECRET_KEY=mi_clave_secreta
ALGORITHM=HS256
EMAIL_USER=correo_del_sistema@gmail.com
EMAIL_PASS=contraseña_de_aplicacion_gmail

------------------------------------------------------------
COMANDOS PARA LEVANTAR DOCKER
------------------------------------------------------------

Desde la raíz del proyecto:

1. Apagar contenedores anteriores:

docker compose down

2. Construir imágenes:

docker compose build

3. Levantar contenedores:

docker compose up -d

4. Verificar estado:

docker compose ps

------------------------------------------------------------
SERVICIOS Y PUERTOS
------------------------------------------------------------

PostgreSQL:
http://localhost:5432

Backend Garita:
http://localhost:8001
Swagger:
http://localhost:8001/docs

Backend Vecino:
http://localhost:8002
Swagger:
http://localhost:8002/docs

Backend Administración:
http://localhost:8003
Swagger:
http://localhost:8003/docs

Frontend:
http://localhost:5173

------------------------------------------------------------
COMANDOS PARA LEVANTAR FRONTEND
------------------------------------------------------------

Desde la raíz del proyecto:

cd frontend

Instalar dependencias:

pnpm install

Levantar frontend:

pnpm dev

Luego abrir:

http://localhost:5173

------------------------------------------------------------
USUARIOS DE PRUEBA
------------------------------------------------------------

Los usuarios deben estar registrados en PostgreSQL con contraseña hasheada.

Roles principales:

ADMINISTRACION:
Correo: administracioon@gmail.com
Rol: ADMIN

VECINO:
Correo: vecinoo@gmail.com
Rol: VECINO

GARITA:
Correo: agentegarita@gmail.com
Rol: AGENTE

------------------------------------------------------------
FUNCIONES PRINCIPALES
------------------------------------------------------------

Panel de Administración:
- Registrar viviendas.
- Modificar viviendas.
- Marcar viviendas como ocupadas o desocupadas.
- Registrar residentes.
- Editar residentes.
- Desactivar residentes.
- Gestionar proveedores frecuentes.
- Actualizar placas de proveedores.
- Consultar historial de placas.
- Ver historial general de visitas.
- Consultar estado del sistema.

Panel de Vecino:
- Crear prerregistro.
- Recibir correo con código QR, código manual, código de confirmación e ID de prerregistro.
- Confirmar o cancelar prerregistro.
- Aprobar o rechazar solicitudes manuales pendientes.
- Validar que el correo ingresado coincida con el residente vigente.

Panel de Garita:
- Validar QR o código manual.
- Registrar visita manual.
- Seleccionar residente según número de casa.
- Registrar salida de visita.
- Buscar placa y mostrar únicamente datos de vivienda:
  Casa
  Dirección
  Descripción
- Consultar estado del sistema.

------------------------------------------------------------
SEGURIDAD DEL SISTEMA
------------------------------------------------------------

El sistema utiliza autenticación por JWT. Cada rol tiene acceso únicamente a su panel correspondiente:

- ADMIN accede al panel de administración.
- VECINO accede al panel vecino.
- AGENTE accede al panel de garita.

Los tokens se manejan de forma separada en frontend para evitar que un usuario de un panel sobrescriba la sesión de otro panel.

Los residentes antiguos quedan como históricos y no pueden autorizar visitas ni generar prerregistros.

------------------------------------------------------------
REGLAS IMPORTANTES DEL SISTEMA
------------------------------------------------------------

1. Una vivienda puede estar OCUPADA o DESOCUPADA.
2. Si una vivienda se marca como DESOCUPADA, sus residentes vigentes pasan a histórico.
3. Los residentes históricos no pueden generar ni confirmar visitas.
4. El correo usado en el prerregistro debe coincidir con el correo del residente vigente.
5. El QR y el código manual son de un solo uso.
6. Si se usa el QR, el código manual queda invalidado.
7. Si se usa el código manual, el QR queda invalidado.
8. La búsqueda de placa solo muestra datos de la vivienda por privacidad.
9. El historial de visitas pertenece al panel de administración.
10. Los mensajes visibles del frontend se muestran en español y sin JSON técnico.

------------------------------------------------------------
BASE DE DATOS
------------------------------------------------------------

La base de datos se crea con PostgreSQL mediante el archivo:

db/init.sql

Tablas principales:
- usuarios
- viviendas
- residentes
- visitantes
- vehiculos
- preregistros
- visitas
- notificaciones
- proveedores_frecuentes
- proveedor_placas_historial
- movimientos_proveedores
- solicitudes_visita_manual

------------------------------------------------------------
COMANDOS ÚTILES DE POSTGRESQL
------------------------------------------------------------

Entrar a PostgreSQL:

docker exec -it garita_postgres psql -U postgres -d garita_db

Ver tablas:

\dt

Ver usuarios:

SELECT id, nombre, correo, rol, activo FROM usuarios;

Ver viviendas:

SELECT id, numero_casa, direccion, estado FROM viviendas;

Ver residentes:

SELECT id, vivienda_id, nombre, correo, tipo_residente, vigente FROM residentes;

Salir de PostgreSQL:

\q

------------------------------------------------------------
PRUEBAS RECOMENDADAS
------------------------------------------------------------

1. Iniciar sesión como administrador.
2. Registrar una vivienda.
3. Registrar un residente.
4. Iniciar sesión como vecino.
5. Crear un prerregistro.
6. Revisar correo recibido.
7. Confirmar el prerregistro.
8. Iniciar sesión como garita.
9. Validar QR o código manual.
10. Registrar salida.
11. Buscar placa.
12. Revisar historial en administración.

------------------------------------------------------------
NOTAS IMPORTANTES
------------------------------------------------------------

- No se incluye .env por seguridad.
- No se incluye .venv porque se genera localmente.
- No se incluye node_modules porque se instala con pnpm.
- Si se modifica init.sql y se necesita recrear la base desde cero, usar:

docker compose down -v
docker compose build
docker compose up -d

Este comando elimina el volumen de PostgreSQL, por lo que también borra los datos registrados.

------------------------------------------------------------
AUTORES
------------------------------------------------------------

Proyecto desarrollado para el curso de Programación III.
Universidad Mariano Gálvez de Guatemala.
Proyecto: Sistema de Garita Tecnológica.