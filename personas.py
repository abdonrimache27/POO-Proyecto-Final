"""Personas que utilizan el estacionamiento."""
from abc import ABC, abstractmethod


class Persona(ABC):
    """Contrato: toda persona describe el rol que cumple."""

    def __init__(self, nombre_completo, documento):
        self.nombre_completo = nombre_completo
        self.__documento = documento

    @property
    def nombre_completo(self):
        return self.__nombre_completo

    @nombre_completo.setter
    def nombre_completo(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("El nombre no puede estar vacío")
        self.__nombre_completo = value.strip()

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
        super().__init__(nombre_completo, documento)
        self.__codigo_usuario = codigo_usuario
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


class Operador(Persona):
    def __init__(self, nombre_completo, documento, codigo_empleado):
        super().__init__(nombre_completo, documento)
        self.__codigo_empleado = codigo_empleado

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
        # Inicializar la base común una sola vez.
        Persona.__init__(self, nombre_completo, documento)
        self.__codigo_usuario = codigo_usuario
        self.__codigo_empleado = codigo_empleado
        self.__autorizado = autorizado

    def describir_rol(self):
        return "Usuario y operador del estacionamiento"

    @property
    def autorizado(self):
        return self.__autorizado

    @property
    def codigo_empleado(self):
        return self.__codigo_empleado

    @property
    def codigo_usuario(self):
        return self.__codigo_usuario

    # display_info se hereda; super() recorre el MRO real.
