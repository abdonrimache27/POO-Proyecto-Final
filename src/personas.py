from validaciones import nombre, dni, codigo
"""Personas que utilizan el estacionamiento."""
from abc import ABC, abstractmethod


class Persona(ABC):
    """Contrato: toda persona describe el rol que cumple."""

    def __init__(self, nombre_completo, documento):
        self.nombre_completo = nombre_completo
        self.__documento = dni(documento)

    @property
    def nombre_completo(self):
        return self.__nombre_completo

    @nombre_completo.setter
    def nombre_completo(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("El nombre no puede estar vacío")
        self.__nombre_completo = nombre(value)

    @abstractmethod
    def describir_rol(self):
        """Devuelve un texto con el rol de la persona."""

    def mostrar_informacion(self):
        print(f"Persona: {self.nombre_completo}")

    @property
    def documento(self):
        return self.__documento


class Usuario(Persona):
    def __init__(self, nombre_completo, documento, codigo_usuario,
                 autorizado=True):
        Persona.__init__(self, nombre_completo, documento)
        self.__codigo_usuario = codigo(codigo_usuario)
        self.autorizado = autorizado

    @property
    def autorizado(self):
        return self.__autorizado

    @autorizado.setter
    def autorizado(self, value):
        if not isinstance(value, bool):
            raise ValueError("La autorización debe ser booleana")
        self.__autorizado = value

    def describir_rol(self):
        return "Usuario del estacionamiento"

    def mostrar_informacion(self):
        print(f"Usuario: {self.__codigo_usuario}")
        super().mostrar_informacion()

    @property
    def codigo_usuario(self):
        return self.__codigo_usuario

    def a_diccionario(self) -> dict:
        return {"nombre": self.nombre_completo, "dni": self.documento,
                "codigo": self.codigo_usuario, "autorizado": self.autorizado}

    @classmethod
    def desde_diccionario(cls, datos: dict):
        return cls(datos["nombre"], datos["dni"], datos["codigo"], datos["autorizado"])


class Operador(Persona):
    def __init__(self, nombre_completo, documento, codigo_empleado):
        super().__init__(nombre_completo, documento)
        self.__codigo_empleado = codigo(codigo_empleado)

    def describir_rol(self):
        return "Operador del estacionamiento"

    def mostrar_informacion(self):
        print(f"Operador: {self.__codigo_empleado}")
        super().mostrar_informacion()

    @property
    def codigo_empleado(self):
        return self.__codigo_empleado


class UsuarioOperador(Usuario, Operador):
    """Persona que también trabaja como operador."""

    def __init__(self, nombre_completo, documento, codigo_usuario,
                 codigo_empleado, autorizado=True):
        Usuario.__init__(self, nombre_completo, documento, codigo_usuario, autorizado)
        self.__codigo_empleado = codigo(codigo_empleado)

    def describir_rol(self):
        return "Usuario y operador del estacionamiento"

    @property
    def codigo_empleado(self):
        return self.__codigo_empleado

    def mostrar_informacion(self):
        print(f"Operador: {self.codigo_empleado}")
        print(f"Usuario: {self.codigo_usuario}")
        Persona.mostrar_informacion(self)
