"""Arranque de la API, CORS y cabeceras de seguridad."""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.apis import auth, publicaciones, solicitudes, usuarios
from app.core.config import ajustes
from app.core.errores import ErrorNegocio

app = FastAPI(title="AlimentaRed", description="API para donar y solicitar alimentos en Huancayo")

app.add_middleware(CORSMiddleware, allow_origins=[ajustes.frontend_url],
                   allow_methods=["*"], allow_headers=["Authorization", "Content-Type"])


@app.middleware("http")
async def cabeceras_de_seguridad(peticion: Request, siguiente):
    respuesta = await siguiente(peticion)
    respuesta.headers["X-Content-Type-Options"] = "nosniff"
    respuesta.headers["X-Frame-Options"] = "DENY"
    respuesta.headers["Referrer-Policy"] = "no-referrer"
    if peticion.url.path not in ("/docs", "/redoc"):  # la documentación carga archivos externos
        respuesta.headers["Content-Security-Policy"] = "default-src 'none'; img-src 'self'"
    return respuesta


@app.exception_handler(ErrorNegocio)
def error_de_negocio(_: Request, error: ErrorNegocio):
    return JSONResponse({"detail": str(error)}, status_code=error.codigo)


for modulo in (auth, publicaciones, solicitudes, usuarios):
    app.include_router(modulo.rutas)

ajustes.carpeta_fotos.mkdir(parents=True, exist_ok=True)
app.mount("/fotos", StaticFiles(directory=ajustes.carpeta_fotos), name="fotos")
