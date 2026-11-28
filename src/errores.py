"""Errores que el programa puede explicar al usuario."""


class ErrorEstacionamiento(ValueError):
    """Una operación no cumple las reglas del estacionamiento."""


class EspacioNoDisponible(ErrorEstacionamiento):
    """La plaza está ocupada o reservada."""


class VehiculoYaIngresado(ErrorEstacionamiento):
    """El vehículo tiene un ingreso abierto."""


class ArchivoDatosInvalido(ErrorEstacionamiento):
    """El archivo no permite recuperar datos válidos."""
