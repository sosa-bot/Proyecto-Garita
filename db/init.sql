-- =========================================================
-- DOCUMENTACIÓN DEL ARCHIVO: db/init.sql
-- =========================================================
-- Descripción:
-- Script SQL inicial para crear tablas, relaciones, restricciones y datos base del sistema.
--
-- Este script crea la estructura principal de la base de datos,
-- sus relaciones, restricciones y datos necesarios para levantar el sistema.
-- =========================================================

-- =========================================================
-- PROYECTO GARITA TECNOLÓGICA
-- BASE DE DATOS ACTUALIZADA
-- =========================================================

-- IMPORTANTE:
-- Estas líneas borran tablas anteriores si existen.
-- Úsalas solo en desarrollo.
DROP TABLE IF EXISTS movimientos_proveedores CASCADE;
DROP TABLE IF EXISTS proveedor_placas_historial CASCADE;
DROP TABLE IF EXISTS proveedores_frecuentes CASCADE;
DROP TABLE IF EXISTS solicitudes_visita_manual CASCADE;
DROP TABLE IF EXISTS notificaciones CASCADE;
DROP TABLE IF EXISTS visitas CASCADE;
DROP TABLE IF EXISTS preregistros CASCADE;
DROP TABLE IF EXISTS vehiculos CASCADE;
DROP TABLE IF EXISTS visitantes CASCADE;
DROP TABLE IF EXISTS residentes CASCADE;
DROP TABLE IF EXISTS viviendas CASCADE;
DROP TABLE IF EXISTS usuarios CASCADE;

-- =========================================================
-- 1. USUARIOS
-- Para login del sistema: ADMIN, AGENTE, VECINO
-- =========================================================

-- TABLA usuarios: almacena información principal relacionada con esta entidad del sistema.
CREATE TABLE usuarios (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    correo VARCHAR(100) UNIQUE NOT NULL,
    password TEXT NOT NULL,
    rol VARCHAR(20) NOT NULL,
    activo BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CHECK (rol IN ('ADMIN', 'AGENTE', 'VECINO'))
);

-- =========================================================
-- 2. VIVIENDAS
-- Cada vivienda tendrá número de casa único generado por backend
-- La dirección no debe repetirse
-- =========================================================

-- TABLA viviendas: almacena información principal relacionada con esta entidad del sistema.
CREATE TABLE viviendas (
    id SERIAL PRIMARY KEY,

    numero_casa INT UNIQUE,
    direccion VARCHAR(150) NOT NULL,
    descripcion TEXT,

    estado VARCHAR(20) DEFAULT 'OCUPADA',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CHECK (estado IN ('OCUPADA', 'DESOCUPADA'))
);

-- Evita duplicar direcciones aunque cambien mayúsculas o espacios
-- ÍNDICE: mejora búsquedas o garantiza unicidad en datos importantes.
CREATE UNIQUE INDEX ux_viviendas_direccion_unica
ON viviendas (LOWER(TRIM(direccion)));

-- =========================================================
-- 3. RESIDENTES
-- Aquí queda el residente actual e históricos
-- =========================================================

-- TABLA residentes: almacena información principal relacionada con esta entidad del sistema.
CREATE TABLE residentes (
    id SERIAL PRIMARY KEY,

    vivienda_id INT NOT NULL,

    nombre VARCHAR(100) NOT NULL,
    correo VARCHAR(100),
    telefono VARCHAR(20),

    tipo_residente VARCHAR(20) NOT NULL,
    vigente BOOLEAN DEFAULT TRUE,

    fecha_inicio TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_fin TIMESTAMP,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (vivienda_id) REFERENCES viviendas(id),

    CHECK (tipo_residente IN ('PROPIETARIO', 'ARRENDATARIO', 'DESOCUPADA')),

    CHECK (
        (
            nombre = '****'
            AND correo IS NULL
            AND telefono IS NULL
            AND tipo_residente = 'DESOCUPADA'
        )
        OR
        (
            nombre <> '****'
            AND correo IS NOT NULL
            AND telefono IS NOT NULL
            AND tipo_residente IN ('PROPIETARIO', 'ARRENDATARIO')
        )
    ),

    CHECK (
        telefono IS NULL OR telefono ~ '^[0-9+]{8,20}$'
    )
);

-- Solo puede existir un residente vigente por vivienda
-- ÍNDICE: mejora búsquedas o garantiza unicidad en datos importantes.
CREATE UNIQUE INDEX ux_residente_tipo_vigente
ON residentes(vivienda_id, tipo_residente)
WHERE vigente = TRUE;

-- =========================================================
-- 4. VISITANTES
-- Puede tener DPI o pasaporte, pero no ambos
-- =========================================================

-- TABLA visitantes: almacena información principal relacionada con esta entidad del sistema.
CREATE TABLE visitantes (
    id SERIAL PRIMARY KEY,

    nombre VARCHAR(100) NOT NULL,
    dpi VARCHAR(13),
    pasaporte VARCHAR(20),
    telefono VARCHAR(20),
    correo VARCHAR(100),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CHECK (
        (dpi IS NOT NULL AND pasaporte IS NULL)
        OR
        (dpi IS NULL AND pasaporte IS NOT NULL)
    ),

    CHECK (dpi IS NULL OR dpi ~ '^[0-9]{13}$'),
    CHECK (pasaporte IS NULL OR pasaporte ~ '^[A-Z0-9]{6,20}$'),
    CHECK (telefono IS NULL OR telefono ~ '^[0-9+]{8,20}$')
);

-- =========================================================
-- 5. VEHICULOS
-- Placas de visitantes normales
-- =========================================================

-- TABLA vehiculos: almacena información principal relacionada con esta entidad del sistema.
CREATE TABLE vehiculos (
    id SERIAL PRIMARY KEY,

    placa VARCHAR(20) UNIQUE NOT NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =========================================================
-- 6. PREREGISTROS
-- Generados por el vecino/residente vigente
-- QR y código manual son de un solo uso
-- =========================================================

-- TABLA preregistros: almacena información principal relacionada con esta entidad del sistema.
CREATE TABLE preregistros (
    id SERIAL PRIMARY KEY,

    vivienda_id INT NOT NULL,
    residente_id INT NOT NULL,

    visitante_nombre VARCHAR(100) NOT NULL,
    dpi VARCHAR(13),
    pasaporte VARCHAR(20),
    telefono VARCHAR(20),
    correo VARCHAR(100),
    placa VARCHAR(20),

    fecha_visita TIMESTAMP NOT NULL,
    fecha_expiracion TIMESTAMP NOT NULL,

    qr_codigo TEXT UNIQUE NOT NULL,
    codigo_manual VARCHAR(30) UNIQUE NOT NULL,
    codigo_confirmacion VARCHAR(60) UNIQUE NOT NULL,

    qr_ruta TEXT,

    confirmado BOOLEAN DEFAULT FALSE,
    usado BOOLEAN DEFAULT FALSE,

    estado VARCHAR(20) DEFAULT 'PENDIENTE',

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (vivienda_id) REFERENCES viviendas(id),
    FOREIGN KEY (residente_id) REFERENCES residentes(id),

    CHECK (
        (dpi IS NOT NULL AND pasaporte IS NULL)
        OR
        (dpi IS NULL AND pasaporte IS NOT NULL)
    ),

    CHECK (dpi IS NULL OR dpi ~ '^[0-9]{13}$'),
    CHECK (pasaporte IS NULL OR pasaporte ~ '^[A-Z0-9]{6,20}$'),
    CHECK (telefono IS NULL OR telefono ~ '^[0-9+]{8,20}$'),

    CHECK (estado IN ('PENDIENTE', 'ACTIVO', 'USADO', 'CANCELADO', 'EXPIRADO'))
);

-- =========================================================
-- 7. VISITAS
-- Registra visitas normales o con QR/código
-- =========================================================

-- TABLA visitas: almacena información principal relacionada con esta entidad del sistema.
CREATE TABLE visitas (
    id SERIAL PRIMARY KEY,

    visitante_id INT,
    vehiculo_id INT,
    vivienda_id INT NOT NULL,
    residente_id INT,

    preregistro_id INT,

    tipo_ingreso VARCHAR(20) NOT NULL,
    tipo_vehiculo VARCHAR(20),
    estado VARCHAR(20) DEFAULT 'ACTIVO',

    fecha_ingreso TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_salida TIMESTAMP,

    registrado_por INT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (visitante_id) REFERENCES visitantes(id),
    FOREIGN KEY (vehiculo_id) REFERENCES vehiculos(id),
    FOREIGN KEY (vivienda_id) REFERENCES viviendas(id),
    FOREIGN KEY (residente_id) REFERENCES residentes(id),
    FOREIGN KEY (preregistro_id) REFERENCES preregistros(id),
    FOREIGN KEY (registrado_por) REFERENCES usuarios(id),

    CHECK (tipo_ingreso IN ('NORMAL', 'QR')),
    CHECK (estado IN ('ACTIVO', 'FINALIZADO')),

    CHECK (
        tipo_vehiculo IS NULL
        OR tipo_vehiculo IN ('A_PIE', 'CARRO', 'MOTO', 'CAMION', 'PANEL', 'OTRO')
    )
);

-- =========================================================
-- 8. NOTIFICACIONES
-- Guarda evidencia de correos enviados
-- =========================================================

-- TABLA notificaciones: almacena información principal relacionada con esta entidad del sistema.
CREATE TABLE notificaciones (
    id SERIAL PRIMARY KEY,

    visita_id INT,
    preregistro_id INT,

    correo_destino VARCHAR(100),
    asunto VARCHAR(200),
    mensaje TEXT,

    enviado BOOLEAN DEFAULT FALSE,
    fecha_envio TIMESTAMP,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (visita_id) REFERENCES visitas(id),
    FOREIGN KEY (preregistro_id) REFERENCES preregistros(id)
);

-- =========================================================
-- 9. SOLICITUDES DE VISITA MANUAL
-- Visitas sin prerregistro que deben ser aprobadas por residente
-- =========================================================

-- TABLA solicitudes_visita_manual: almacena información principal relacionada con esta entidad del sistema.
CREATE TABLE solicitudes_visita_manual (
    id SERIAL PRIMARY KEY,

    vivienda_id INT NOT NULL,
    residente_id INT NOT NULL,

    visitante_nombre VARCHAR(100) NOT NULL,
    dpi VARCHAR(13),
    pasaporte VARCHAR(20),
    telefono VARCHAR(20),
    correo VARCHAR(100),

    tipo_vehiculo VARCHAR(20) NOT NULL,
    placa VARCHAR(20),

    codigo_autorizacion VARCHAR(60) UNIQUE NOT NULL,

    estado VARCHAR(20) DEFAULT 'PENDIENTE',

    visita_id INT,

    solicitado_por INT,

    fecha_solicitud TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_respuesta TIMESTAMP,

    observacion TEXT,

    FOREIGN KEY (vivienda_id) REFERENCES viviendas(id),
    FOREIGN KEY (residente_id) REFERENCES residentes(id),
    FOREIGN KEY (visita_id) REFERENCES visitas(id),
    FOREIGN KEY (solicitado_por) REFERENCES usuarios(id),

    CHECK (
        (dpi IS NOT NULL AND pasaporte IS NULL)
        OR
        (dpi IS NULL AND pasaporte IS NOT NULL)
    ),

    CHECK (dpi IS NULL OR dpi ~ '^[0-9]{13}$'),
    CHECK (pasaporte IS NULL OR pasaporte ~ '^[A-Z0-9]{6,20}$'),
    CHECK (telefono IS NULL OR telefono ~ '^[0-9+]{8,20}$'),

    CHECK (tipo_vehiculo IN ('A_PIE', 'CARRO', 'MOTO', 'CAMION', 'PANEL', 'OTRO')),

    CHECK (
        (
            tipo_vehiculo = 'A_PIE'
            AND (placa IS NULL OR placa = '')
        )
        OR
        (
            tipo_vehiculo IN ('CARRO', 'MOTO', 'CAMION', 'PANEL')
            AND placa IS NOT NULL
            AND placa <> ''
        )
        OR
        (
            tipo_vehiculo = 'OTRO'
        )
    ),

    CHECK (estado IN ('PENDIENTE', 'APROBADA', 'RECHAZADA', 'CANCELADA'))
);

-- =========================================================
-- 10. PROVEEDORES FRECUENTES
-- Camiones, repartidores, servicios frecuentes
-- =========================================================

-- TABLA proveedores_frecuentes: almacena información principal relacionada con esta entidad del sistema.
CREATE TABLE proveedores_frecuentes (
    id SERIAL PRIMARY KEY,

    nombre VARCHAR(100) NOT NULL,
    empresa VARCHAR(100),
    tipo_servicio VARCHAR(100),

    codigo_unico VARCHAR(30) UNIQUE NOT NULL,
    placa_actual VARCHAR(20),

    activo BOOLEAN DEFAULT TRUE,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =========================================================
-- 11. HISTORIAL DE PLACAS DE PROVEEDORES
-- Para guardar placas anteriores si cambia
-- =========================================================

-- TABLA proveedor_placas_historial: almacena información principal relacionada con esta entidad del sistema.
CREATE TABLE proveedor_placas_historial (
    id SERIAL PRIMARY KEY,

    proveedor_id INT NOT NULL,
    placa VARCHAR(20) NOT NULL,

    fecha_inicio TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_fin TIMESTAMP,

    vigente BOOLEAN DEFAULT TRUE,

    FOREIGN KEY (proveedor_id) REFERENCES proveedores_frecuentes(id)
);

-- =========================================================
-- 12. MOVIMIENTOS DE PROVEEDORES
-- Entradas y salidas de proveedores frecuentes
-- =========================================================

-- TABLA movimientos_proveedores: almacena información principal relacionada con esta entidad del sistema.
CREATE TABLE movimientos_proveedores (
    id SERIAL PRIMARY KEY,

    proveedor_id INT NOT NULL,
    vivienda_id INT,

    placa VARCHAR(20) NOT NULL,

    fecha_ingreso TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_salida TIMESTAMP,

    estado VARCHAR(20) DEFAULT 'ACTIVO',

    registrado_por INT,

    observacion TEXT,

    FOREIGN KEY (proveedor_id) REFERENCES proveedores_frecuentes(id),
    FOREIGN KEY (vivienda_id) REFERENCES viviendas(id),
    FOREIGN KEY (registrado_por) REFERENCES usuarios(id),

    CHECK (estado IN ('ACTIVO', 'FINALIZADO'))
);
