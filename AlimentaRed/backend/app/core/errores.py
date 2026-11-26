"""Errores de las reglas de negocio. main.py los convierte en respuestas HTTP."""


class ErrorNegocio(Exception):
    codigo = 400


class NoAutenticado(ErrorNegocio):
    codigo = 401


class Prohibido(ErrorNegocio):
    codigo = 403


class NoEncontrado(ErrorNegocio):
    codigo = 404


class Conflicto(ErrorNegocio):
    codigo = 409


class DemasiadosIntentos(ErrorNegocio):
    codigo = 429
