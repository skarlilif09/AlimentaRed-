/* ============================================================
   AlimentaRed - Base de datos en SQL Server
   Abrir en SQL Server Management Studio y presionar F5.
   ============================================================ */

IF DB_ID(N'alimentared') IS NULL
    CREATE DATABASE alimentared;
GO

USE alimentared;
GO

SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;  -- necesario para el índice con filtro
GO

CREATE TABLE usuarios (
    id          INT IDENTITY(1,1) PRIMARY KEY,
    nombre      NVARCHAR(100) NOT NULL,
    correo      NVARCHAR(120) NOT NULL UNIQUE,
    clave_hash  NVARCHAR(100) NOT NULL,
    rol         NVARCHAR(20)  NOT NULL
                CHECK (rol IN (N'donante', N'beneficiario', N'administrador')),
    telefono    NVARCHAR(9)   NOT NULL,
    distrito    NVARCHAR(30)  NOT NULL,
    activo      BIT           NOT NULL DEFAULT 1,
    creado_en   DATETIME2     NOT NULL DEFAULT SYSDATETIME()
);

CREATE TABLE categorias (
    id      INT IDENTITY(1,1) PRIMARY KEY,
    nombre  NVARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE publicaciones (
    id                     INT IDENTITY(1,1) PRIMARY KEY,
    donante_id             INT           NOT NULL REFERENCES usuarios(id),
    categoria_id           INT           NOT NULL REFERENCES categorias(id),
    titulo                 NVARCHAR(80)  NOT NULL,
    descripcion            NVARCHAR(500) NOT NULL,
    cantidad_total         INT           NOT NULL,
    cantidad_disponible    INT           NOT NULL,
    unidad                 NVARCHAR(20)  NOT NULL,
    fecha_vencimiento      DATE          NOT NULL,
    limite_recojo          DATETIME2     NOT NULL,
    conservacion           NVARCHAR(150) NOT NULL,
    requiere_refrigeracion BIT           NOT NULL DEFAULT 0,
    declara_buen_estado    BIT           NOT NULL,
    distrito               NVARCHAR(30)  NOT NULL,
    direccion_recojo       NVARCHAR(150) NOT NULL,
    estado                 NVARCHAR(20)  NOT NULL DEFAULT N'disponible'
                           CHECK (estado IN (N'disponible', N'reservada', N'entregada')),
    imagen                 NVARCHAR(60)  NULL,
    eliminada              BIT           NOT NULL DEFAULT 0,
    creada_en              DATETIME2     NOT NULL DEFAULT SYSDATETIME(),
    CONSTRAINT ck_cantidad_total CHECK (cantidad_total > 0),
    CONSTRAINT ck_cantidad_disponible
        CHECK (cantidad_disponible >= 0 AND cantidad_disponible <= cantidad_total)
);

CREATE TABLE solicitudes (
    id              INT IDENTITY(1,1) PRIMARY KEY,
    publicacion_id  INT           NOT NULL REFERENCES publicaciones(id),
    beneficiario_id INT           NOT NULL REFERENCES usuarios(id),
    cantidad        INT           NOT NULL,
    mensaje         NVARCHAR(300) NOT NULL DEFAULT N'',
    estado          NVARCHAR(20)  NOT NULL DEFAULT N'pendiente'
                    CHECK (estado IN (N'pendiente', N'aceptada', N'rechazada',
                                      N'cancelada', N'entregada')),
    respuesta_vista BIT           NOT NULL DEFAULT 1,
    creada_en       DATETIME2     NOT NULL DEFAULT SYSDATETIME(),
    respondida_en   DATETIME2     NULL,
    CONSTRAINT ck_solicitud_cantidad CHECK (cantidad > 0)
);
GO

-- Índices para las búsquedas
CREATE INDEX ix_usuarios_distrito ON usuarios(distrito);
CREATE INDEX ix_publicaciones_donante_id ON publicaciones(donante_id);
CREATE INDEX ix_publicaciones_categoria_id ON publicaciones(categoria_id);
CREATE INDEX ix_publicaciones_distrito ON publicaciones(distrito);
CREATE INDEX ix_publicaciones_estado ON publicaciones(estado);
CREATE INDEX ix_solicitudes_publicacion_id ON solicitudes(publicacion_id);
CREATE INDEX ix_solicitudes_beneficiario_id ON solicitudes(beneficiario_id);

-- Evita dos solicitudes activas del mismo beneficiario para la misma publicación
CREATE UNIQUE INDEX ux_solicitud_activa
    ON solicitudes(publicacion_id, beneficiario_id)
    WHERE estado IN (N'pendiente', N'aceptada');
GO

INSERT INTO categorias (nombre) VALUES
    (N'Frutas'),
    (N'Verduras'),
    (N'Panadería y pasteles'),
    (N'Comida preparada'),
    (N'Abarrotes'),
    (N'Otros');
GO
