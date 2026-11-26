# AlimentaRed

Aplicación web para donar alimentos próximos a vencer en Huancayo.
Angular 21 + FastAPI + SQL Server.

## Qué necesitas instalar (Windows)

1. SQL Server Express y SQL Server Management Studio (SSMS)
2. ODBC Driver 18 for SQL Server
3. Python 3.11 a 3.15 (marca "Add Python to PATH")
4. Node.js 22.12 o superior
5. Visual Studio Code

## 1. Crear la base de datos (una sola vez)

Abre `database/alimentared.sql` en SSMS, conéctate a `localhost\SQLEXPRESS` y presiona **F5**.

### Si quieres entrar con contraseña (opcional)

1. En SSMS: clic derecho en el servidor > Propiedades > Seguridad >
   "Modo de autenticación de SQL Server y de Windows". Luego reinicia el servidor.
2. Ejecuta `database/usuario_con_clave.sql`.
3. En el archivo `.env` usa la línea `DATABASE_URL` que lleva `alimentared_app`.

## 2. Backend

En una terminal (CMD), dentro de la carpeta `backend`:

    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    copy .env.example .env

Abre `.env`, cambia `SECRET_KEY` por un texto largo y revisa el nombre de tu servidor.
Luego carga los datos de ejemplo (una sola vez) y enciende la API:

    python -m app.datos_demo
    uvicorn app.main:app --reload

La documentación de la API está en http://localhost:8000/docs

## 3. Frontend

En **otra** terminal (también CMD), dentro de la carpeta `frontend`:

    npm install
    npm start

Abre http://localhost:4200

Si `npm install` avisa de "vulnerabilities", no ejecutes `npm audit fix --force`: puede
cambiar versiones y dañar el proyecto.

## Las siguientes veces

No hay que instalar nada de nuevo. Abre dos terminales CMD y déjalas abiertas.

Terminal 1, en `backend`:

    .venv\Scripts\activate
    uvicorn app.main:app --reload

Terminal 2, en `frontend`:

    npm start

Luego abre http://localhost:4200

## Si algo falla

| Lo que ves | Qué hacer |
|---|---|
| La página dice "No hay conexión con el servidor" | Revisa que la terminal 1 siga abierta y mira el error que muestra. Revisa también que SQL Server esté encendido |
| "Server is not found" o "error: 26" | Pon en `.env` el nombre de servidor que usas en SSMS. Si no es Express, suele ser `localhost` |
| "Data source name not found" (IM002) | Falta instalar ODBC Driver 18 |
| "Cannot open database" o "Login failed" | Ejecuta `alimentared.sql`. Con contraseña, activa el modo mixto y reinicia el servidor |
| SSMS no conecta por el certificado | Marca "Certificado de servidor de confianza" |
| "Invalid object name" | La base está sin tablas: ejecuta `alimentared.sql` |
| `python` o `npm` no se reconoce | Reinstala marcando la opción de PATH y abre otra terminal |
| El catálogo está vacío | Los alimentos de ejemplo ya vencieron: borra la base y cárgalos otra vez (más abajo) |
| Abriste `127.0.0.1:4200` y no carga datos | Usa `http://localhost:4200` |

## Cuentas de ejemplo (contraseña: Demo1234)

| Rol | Correo |
|---|---|
| Administrador | admin@example.com |
| Donante | fruteria@example.com |
| Donante | panaderia@example.com |
| Beneficiario | olla@example.com |
| Beneficiario | comedor@example.com |

Estas cuentas son solo para la demostración. Para crear tu propio administrador:
`python -m app.crear_admin`

Los alimentos de ejemplo vencen a los pocos días. Antes de sustentar, vacía las tablas
(o borra la base) y repite los pasos de la base de datos y `datos_demo`.

Para borrar la base y empezar otra vez, en SSMS:

    USE master;
    ALTER DATABASE alimentared SET SINGLE_USER WITH ROLLBACK IMMEDIATE;
    DROP DATABASE alimentared;

## Pruebas (12)

Con el entorno activado, dentro de `backend`:

    python -m pytest

Usan una base temporal SQLite. Para probarlas en SQL Server, crea en SSMS una base vacía
con `CREATE DATABASE alimentared_test;` y ejecuta:

    set TEST_DATABASE_URL=mssql+pyodbc://@localhost\SQLEXPRESS/alimentared_test?driver=ODBC+Driver+18+for+SQL+Server^&TrustServerCertificate=yes
    python -m pytest

## Carpetas

    database/            script de SQL Server
    backend/app/
      main.py            arranque, CORS y cabeceras de seguridad
      apis/              rutas
      schemas/           validación de datos
      services/          reglas de negocio
      repositories/      consultas
      models/            tablas
      core/              configuración, conexión y seguridad
    frontend/src/app/
      interfaces/  services/  componentes/  paginas/  core/

## Licencias y créditos

- MIT: Angular, FastAPI, SQLAlchemy, Pydantic, pydantic-settings, PyJWT, pytest, pyodbc
- MIT-CMU: Pillow · Apache 2.0: RxJS, TypeScript, bcrypt, python-multipart, tzdata
- BSD 3: Uvicorn, HTTPX · 0BSD: tslib · Unlicense: email-validator
- SIL OFL 1.1: tipografía Inter
- Licencia de Microsoft: SQL Server Express y ODBC Driver 18
- Fotografías: Unsplash, licencia CC0 (colección github.com/cslr/cc0pictures)

Programado con apoyo de un asistente de IA (Claude), como se declara en el informe.
