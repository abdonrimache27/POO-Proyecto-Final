"""Tarifas y registro de los cobros del estacionamiento."""
from decimal import Decimal, InvalidOperation
from validaciones import texto


def importe(valor):
    try:
        monto = Decimal(str(valor))
    except (InvalidOperation, ValueError):
        raise ValueError('Ingrese un importe válido') from None
    if not monto.is_finite() or monto < 0 or monto.as_tuple().exponent < -2:
        raise ValueError('El importe debe ser positivo y tener como máximo dos decimales')
    return monto.quantize(Decimal('0.01'))


class Tarifario:
    def __init__(self):
        self.__tarifas = {'motocicleta': Decimal('2.00'),
                          'mototaxi': Decimal('3.00'),
                          'auto': Decimal('5.00'),
                          'camioneta': Decimal('7.00')}

    @property
    def tarifas(self):
        return tuple(self.__tarifas.items())

    def tarifa(self, tipo):
        if tipo == 'moto':
            tipo = 'motocicleta'
        if tipo not in self.__tarifas:
            raise ValueError('No existe tarifa para el vehículo')
        return self.__tarifas[tipo]

    def actualizar(self, tipo, valor):
        self.tarifa(tipo)
        valor = importe(valor)
        if valor <= 0:
            raise ValueError('La tarifa debe ser mayor que cero')
        self.__tarifas['motocicleta' if tipo == 'moto' else tipo] = valor


class Cotizacion:
    def __init__(self, registro, salida, tarifa):
        if salida < registro.entrada:
            raise ValueError('La salida no puede ser anterior al ingreso')
        self.__registro = registro
        self.__salida = salida
        self.__tarifa = importe(tarifa)
        duracion = salida - registro.entrada
        hora = 3600 * 1000000
        microsegundos = ((duracion.days * 86400 + duracion.seconds) * 1000000
                        + duracion.microseconds)
        self.__horas = max(1, (microsegundos + hora - 1) // hora)

    @property
    def registro(self):
        return self.__registro

    @property
    def salida(self):
        return self.__salida

    @property
    def tarifa(self):
        return self.__tarifa

    @property
    def horas(self):
        return self.__horas

    @property
    def total(self):
        return self.tarifa * self.horas

    def detalle(self):
        return (f'Ticket: {self.registro.codigo:06d}\n'
                f'Propietario: {self.registro.usuario.nombre_completo}\n'
                f'Placa: {self.registro.vehiculo.placa}\n'
                f'Ingreso: {self.registro.entrada:%d/%m/%Y %H:%M:%S}\n'
                f'Salida: {self.salida:%d/%m/%Y %H:%M:%S}\n'
                f'Horas cobradas: {self.horas}\n'
                f'Tarifa por hora iniciada: S/ {self.tarifa:.2f}\n'
                f'TOTAL A PAGAR: S/ {self.total:.2f}')


class Pago:
    MEDIOS = ('efectivo', 'yape', 'plin', 'bipay',
              'tarjeta de crédito', 'tarjeta de débito')

    def __init__(self, numero, cotizacion, medio, recibido=None, referencia=''):
        if medio not in self.MEDIOS:
            raise ValueError('Medio de pago no admitido')
        self.__numero = numero
        self.__cotizacion = cotizacion
        self.__medio = medio
        if medio == 'efectivo':
            recibido = importe(recibido)
            if recibido < cotizacion.total:
                raise ValueError('El efectivo recibido no cubre el total')
            self.__recibido = recibido
            self.__referencia = ''
        else:
            self.__referencia = texto(referencia, 'Referencia de operación', 60)
            self.__recibido = cotizacion.total

    @property
    def numero(self):
        return self.__numero

    @property
    def cotizacion(self):
        return self.__cotizacion

    @property
    def medio(self):
        return self.__medio

    @property
    def total(self):
        return self.cotizacion.total

    @property
    def vuelto(self):
        return self.__recibido - self.total

    @property
    def referencia(self):
        return self.__referencia

    def comprobante(self):
        detalle = (f'\nCOMPROBANTE INTERNO {self.numero:06d}\n'
                   f'{self.cotizacion.detalle()}\nMedio: {self.medio}\n')
        if self.medio == 'efectivo':
            detalle += f'Recibido: S/ {self.__recibido:.2f}\nVuelto: S/ {self.vuelto:.2f}\n'
        else:
            detalle += f'Referencia: {self.referencia}\n'
        return detalle + 'Pago registrado. Documento interno sin valor tributario.'
