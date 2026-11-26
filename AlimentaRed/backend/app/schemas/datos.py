"""Validación de los datos que entran y salen de la API."""
from datetime import date, datetime
from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, EmailStr, Field, StringConstraints, field_validator


def _sin_etiquetas(valor: str) -> str:
    if "<" in valor or ">" in valor:
        raise ValueError("No uses los símbolos < ni >")
    return valor


def _largo_sql(maximo: int):
    """SQL Server cuenta los emojis como 2 caracteres en una columna NVARCHAR."""
    def verificar(valor: str) -> str:
        if len(valor.encode("utf-16-le")) // 2 > maximo:
            raise ValueError("El texto es demasiado largo")
        return valor
    return verificar


def texto(minimo: int, maximo: int):
    return Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=minimo, max_length=maximo),
        AfterValidator(_sin_etiquetas),
        AfterValidator(_largo_sql(maximo)),
    ]


Distrito = Literal["Huancayo", "El Tambo", "Chilca"]
Unidad = Literal["unidades", "kg", "paquetes", "raciones"]
Telefono = Annotated[str, StringConstraints(pattern=r"^9\d{8}$")]


class Registro(BaseModel):
    nombre: texto(3, 100)
    correo: EmailStr
    clave: str = Field(min_length=8, max_length=72)
    rol: Literal["donante", "beneficiario"]  # el administrador no se registra aquí
    telefono: Telefono
    distrito: Distrito
    acepta_datos: bool

    @field_validator("correo")
    @classmethod
    def correo_corto(cls, valor: str) -> str:
        if len(valor) > 120:  # tamaño de la columna
            raise ValueError("El correo es demasiado largo")
        return valor

    @field_validator("clave")
    @classmethod
    def letras_y_numeros(cls, valor: str) -> str:
        if not (any(c.isalpha() for c in valor) and any(c.isdigit() for c in valor)):
            raise ValueError("La contraseña debe tener letras y números")
        if len(valor.encode()) > 72:
            raise ValueError("La contraseña es demasiado larga")
        return valor

    @field_validator("acepta_datos")
    @classmethod
    def debe_aceptar(cls, valor: bool) -> bool:
        if not valor:
            raise ValueError("Debes aceptar el uso de tus datos")
        return valor


class Login(BaseModel):
    correo: EmailStr
    clave: str = Field(min_length=1, max_length=72)


class PerfilEntrada(BaseModel):
    nombre: texto(3, 100)
    telefono: Telefono
    distrito: Distrito


class UsuarioSalida(BaseModel):
    """Nunca incluye clave_hash."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    correo: str
    rol: str
    telefono: str
    distrito: str
    activo: bool


class Token(BaseModel):
    token: str
    usuario: UsuarioSalida


class EstadoUsuario(BaseModel):
    activo: bool


class CategoriaSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str


class PublicacionEntrada(BaseModel):
    categoria_id: int
    titulo: texto(3, 80)
    descripcion: texto(10, 500)
    cantidad_total: int = Field(gt=0, le=10000)
    unidad: Unidad
    fecha_vencimiento: date
    limite_recojo: datetime
    conservacion: texto(3, 150)
    requiere_refrigeracion: bool = False
    declara_buen_estado: bool
    distrito: Distrito
    direccion_recojo: texto(5, 150)

    @field_validator("limite_recojo")
    @classmethod
    def sin_zona(cls, valor: datetime) -> datetime:
        return valor.replace(tzinfo=None)


class PublicacionSalida(BaseModel):
    id: int
    donante_id: int
    donante: str
    categoria_id: int
    categoria: str
    titulo: str
    descripcion: str
    cantidad_total: int
    cantidad_disponible: int
    unidad: str
    fecha_vencimiento: date
    limite_recojo: datetime
    conservacion: str
    requiere_refrigeracion: bool
    distrito: str
    direccion_recojo: str | None  # solo con sesión iniciada
    estado: str
    imagen: str | None


class Pagina(BaseModel):
    items: list[PublicacionSalida]
    total: int
    pagina: int
    paginas: int


class SolicitudEntrada(BaseModel):
    publicacion_id: int
    cantidad: int = Field(gt=0)
    mensaje: texto(0, 300) = ""


class CambioEstado(BaseModel):
    estado: Literal["aceptada", "rechazada", "cancelada", "entregada"]


class SolicitudSalida(BaseModel):
    id: int
    publicacion_id: int
    titulo: str
    unidad: str
    donante: str
    beneficiario: str
    cantidad: int
    mensaje: str
    estado: str
    respuesta_nueva: bool
    creada_en: datetime
    limite_recojo: datetime
    direccion_recojo: str
    whatsapp: str | None  # solo cuando está aceptada


class Avisos(BaseModel):
    total: int


class Estadisticas(BaseModel):
    alimentos_disponibles: int
    entregas_completadas: int
    donantes: int
