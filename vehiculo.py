from validaciones import placa as validar_placa, texto
"""Vehículo: clase concreta y propiedad validada."""


class Vehiculo:
    def __init__(self, placa, marca, modelo, color, tipo):
        if not isinstance(placa, str) or not placa.strip():
            raise ValueError("La placa es obligatoria")
        self.__placa = validar_placa(placa)
        self.__marca = texto(marca, "Marca", 40)
        self.__modelo = texto(modelo, "Modelo", 40)
        self.__color = texto(color, "Color", 40)
        self.tipo = tipo

    @property
    def placa(self):
        """Identidad de solo lectura para evitar duplicados."""
        return self.__placa

    @property
    def tipo(self):
        return self.__tipo

    @tipo.setter
    def tipo(self, value):
        if value not in ("auto", "moto"):
            raise ValueError("Tipo permitido: auto o moto")
        self.__tipo = value

    @property
    def color(self):
        return self.__color

    @property
    def marca(self):
        return self.__marca

    @property
    def modelo(self):
        return self.__modelo
