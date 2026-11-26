/* OPCIONAL: usuario de SQL Server con contraseña para la aplicación.
   Ejecutar DESPUÉS de alimentared.sql. */
USE master;
GO

IF SUSER_ID(N'alimentared_app') IS NULL
    CREATE LOGIN alimentared_app
    WITH PASSWORD = N'Comida.Huanca2026', DEFAULT_DATABASE = alimentared;
GO

USE alimentared;
GO

IF USER_ID(N'alimentared_app') IS NULL
    CREATE USER alimentared_app FOR LOGIN alimentared_app;

-- Solo puede leer y modificar datos; no puede borrar tablas
ALTER ROLE db_datareader ADD MEMBER alimentared_app;
ALTER ROLE db_datawriter ADD MEMBER alimentared_app;
GO
