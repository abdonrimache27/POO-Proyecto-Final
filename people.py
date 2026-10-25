"""Personas: propiedades, contrato abstracto y herencia."""
from abc import ABC, abstractmethod


class Person(ABC):
    """Contrato: toda persona describe el rol que cumple."""

    def __init__(self, full_name, document):
        self.full_name = full_name
        self.document = document

    @property
    def full_name(self):
        return self._full_name

    @full_name.setter
    def full_name(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("El nombre no puede estar vacío")
        self._full_name = value.strip()

    @abstractmethod
    def describe_role(self):
        """Devuelve un texto con el rol de la persona."""

    def display_info(self):
        print(f"Persona: {self.full_name}")


class User(Person):
    def __init__(self, full_name, document, user_code,
                 authorized=True):
        super().__init__(full_name, document)
        self.user_code = user_code
        self.authorized = authorized

    @property
    def authorized(self):
        return self._authorized

    @authorized.setter
    def authorized(self, value):
        if not isinstance(value, bool):
            raise ValueError("La autorización debe ser booleana")
        self._authorized = value

    def describe_role(self):
        return "Usuario del estacionamiento"

    def display_info(self):
        print(f"Usuario: {self.user_code}")
        super().display_info()


class Operator(Person):
    def __init__(self, full_name, document, employee_code):
        super().__init__(full_name, document)
        self.employee_code = employee_code

    def describe_role(self):
        return "Operador del estacionamiento"

    def display_info(self):
        print(f"Operador: {self.employee_code}")
        super().display_info()


class UserOperator(User, Operator):
    """Una misma persona tiene los dos roles (diamante)."""

    def __init__(self, full_name, document, user_code,
                 employee_code, authorized=True):
        # Inicializar la base común una sola vez.
        Person.__init__(self, full_name, document)
        self.user_code = user_code
        self.employee_code = employee_code
        self.authorized = authorized

    def describe_role(self):
        return "Usuario y operador del estacionamiento"

    # display_info se hereda; super() recorre el MRO real.
