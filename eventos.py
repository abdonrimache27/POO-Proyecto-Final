from validaciones import texto
"""Registros que guardan referencias a otros objetos."""


class Registro:
    def __init__(self, codigo, usuario, vehiculo, espacio, entrada):
        self.__codigo = codigo
        self.__usuario = usuario
        self.__vehiculo = vehiculo
        self.__espacio = espacio
        self.__entrada = entrada
        self.__salida = None

    @property
    def salida(self):
        return self.__salida

    def cerrar(self, momento):
        if self.salida is not None:
            raise ValueError("El registro ya está cerrado")
        if momento < self.__entrada:
            raise ValueError("La salida precede al ingreso")
        self.__salida = momento

    def minutos_permanencia(self):
        if self.salida is None:
            raise ValueError("Primero registre la salida")
        delta = self.salida - self.__entrada
        return int(delta.total_seconds() // 60)

    @property
    def codigo(self):
        return self.__codigo

    @property
    def entrada(self):
        return self.__entrada

    @property
    def espacio(self):
        return self.__espacio

    @property
    def usuario(self):
        return self.__usuario

    @property
    def vehiculo(self):
        return self.__vehiculo


class Reserva:
    """Reserva inmediata: retiene el espacio hasta end."""

    def __init__(self, codigo, usuario, vehiculo, espacio, inicio, fin):
        if fin <= inicio:
            raise ValueError("El fin debe ser posterior al inicio")
        self.__codigo = codigo
        self.__usuario = usuario
        self.__vehiculo = vehiculo
        self.__espacio = espacio
        self.__inicio = inicio
        self.__fin = fin
        self.__estado = "activa"

    @property
    def estado(self):
        return self.__estado

    def es_valida(self, momento):
        return (self.estado == "activa"
                and self.__inicio <= momento < self.__fin)

    def finalizar(self, estado):
        if self.estado != "activa":
            raise ValueError("La reserva ya terminó")
        if estado not in ("utilizada", "cancelada", "vencida"):
            raise ValueError("Estado de cierre inválido")
        self.__estado = estado

    @property
    def codigo(self):
        return self.__codigo

    @property
    def espacio(self):
        return self.__espacio

    @property
    def fin(self):
        return self.__fin

    @property
    def inicio(self):
        return self.__inicio

    @property
    def usuario(self):
        return self.__usuario

    @property
    def vehiculo(self):
        return self.__vehiculo


class Incidencia:
    """Las referencias son opcionales: el evento puede ser general."""

    def __init__(self, codigo, momento, tipo, descripcion,
                 usuario=None, vehiculo=None, espacio=None):
        if not descripcion.strip():
            raise ValueError("Describa la incidencia")
        self.__codigo = codigo
        self.__momento = momento
        self.__tipo = texto(tipo, "Tipo", 40)
        self.__descripcion = texto(descripcion, "Descripción", 300)
        self.__usuario = usuario
        self.__vehiculo = vehiculo
        self.__espacio = espacio

    def detalle(self):
        return f"{self.__codigo} | {self.__tipo}: {self.__descripcion}"

    @property
    def codigo(self):
        return self.__codigo

    @property
    def descripcion(self):
        return self.__descripcion

    @property
    def espacio(self):
        return self.__espacio

    @property
    def momento(self):
        return self.__momento

    @property
    def tipo(self):
        return self.__tipo

    @property
    def usuario(self):
        return self.__usuario

    @property
    def vehiculo(self):
        return self.__vehiculo
