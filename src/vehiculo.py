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
        self.__propietario = None

    @property
    def propietario(self):
        return self.__propietario

    def asignar_propietario(self, usuario):
        from personas import Usuario
        if not isinstance(usuario, Usuario):
            raise ValueError('Seleccione un propietario válido')
        if self.__propietario is not None:
            raise ValueError('El vehículo ya tiene propietario')
        self.__propietario = usuario

    @property
    def placa(self):
        """Identidad de solo lectura para evitar duplicados."""
        return self.__placa

    @property
    def tipo(self):
        return self.__tipo

    @tipo.setter
    def tipo(self, value):
        if value not in ("auto", "moto", "motocicleta", "mototaxi", "camioneta"):
            raise ValueError("Tipo de vehículo no admitido")
        if hasattr(self, "TIPO") and value != self.TIPO:
            raise ValueError("El tipo corresponde a la clase del vehículo")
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

    def a_diccionario(self) -> dict:
        return {"tipo": self.tipo, "placa": self.placa, "marca": self.marca,
                "modelo": self.modelo, "color": self.color,
                "propietario": self.propietario.codigo_usuario if self.propietario else None}

    @classmethod
    def desde_diccionario(cls, datos: dict):
        clases = {clase.TIPO: clase for clase in (Motocicleta, Mototaxi, Auto, Camioneta)}
        clase = clases[datos["tipo"]] if cls is Vehiculo else cls
        if datos["tipo"] != clase.TIPO:
            raise ValueError("El tipo guardado no corresponde al vehículo")
        return clase(datos["placa"], datos["marca"], datos["modelo"], datos["color"])


class Motocicleta(Vehiculo):
    TIPO = "motocicleta"
    def __init__(self, placa, marca, modelo, color):
        super().__init__(placa, marca, modelo, color, "motocicleta")


class Mototaxi(Vehiculo):
    TIPO = "mototaxi"
    def __init__(self, placa, marca, modelo, color):
        super().__init__(placa, marca, modelo, color, "mototaxi")


class Auto(Vehiculo):
    TIPO = "auto"
    def __init__(self, placa, marca, modelo, color):
        super().__init__(placa, marca, modelo, color, "auto")


class Camioneta(Vehiculo):
    TIPO = "camioneta"
    def __init__(self, placa, marca, modelo, color):
        super().__init__(placa, marca, modelo, color, "camioneta")
