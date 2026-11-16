from cobros import Tarifario, Cotizacion, Pago
"""Administración de espacios y operaciones."""
from eventos import Registro, Reserva, Incidencia


class Espacio:
    def __init__(self, numero, zona, tipo_permitido):
        if tipo_permitido not in ("auto", "moto", "motocicleta", "mototaxi", "camioneta"):
            raise ValueError("Tipo de espacio inválido")
        self.__numero = numero
        self.__zona = zona
        self.__tipo_permitido = tipo_permitido
        self.__estado = "disponible"

    @property
    def estado(self):
        return self.__estado

    def esta_disponible(self):
        return self.estado == "disponible"

    def admite(self, vehiculo):
        return self.__tipo_permitido == vehiculo.tipo

    def _cambiar_estado(self, estado):
        # Uso interno: ParkingLot coordina todas las transiciones.
        self.__estado = estado

    @property
    def numero(self):
        return self.__numero

    @property
    def tipo_permitido(self):
        return self.__tipo_permitido

    @property
    def zona(self):
        return self.__zona


class Estacionamiento:
    """Propietario de los espacios creados con add_space()."""

    def __init__(self, nombre):
        self.__nombre = nombre
        self.__espacios = []
        self.__registros = []
        self.__reservas = []
        self.__incidencias = []
        self.__tarifario = Tarifario()
        self.__pagos = []
        self.__tarifas_ingreso = {}

    def agregar_espacio(self, numero, zona, tipo_permitido):
        for espacio in self.__espacios:
            if espacio.numero == numero:
                raise ValueError("Número de espacio repetido")
        espacio = Espacio(numero, zona, tipo_permitido)
        self.__espacios.append(espacio)
        return espacio

    def _buscar_espacio(self, numero):
        for espacio in self.__espacios:
            if espacio.numero == numero:
                return espacio
        raise ValueError("El espacio no existe")

    def _validar_acceso(self, usuario, vehiculo, espacio):
        if not usuario.autorizado:
            raise ValueError("Usuario no autorizado")
        if not espacio.admite(vehiculo):
            raise ValueError("Tipo de vehículo incompatible")
        for record in self.__registros:
            if (record.vehiculo.placa == vehiculo.placa
                    and record.salida is None):
                raise ValueError("El vehículo ya está dentro")

    def actualizar(self, momento):
        """Libera reservas vencidas al consultar u operar."""
        for booking in self.__reservas:
            if booking.estado == "activa" and momento >= booking.fin:
                booking.finalizar("vencida")
                booking.espacio._cambiar_estado("disponible")

    def contar_disponibles(self, momento):
        self.actualizar(momento)
        return sum(s.esta_disponible() for s in self.__espacios)

    def reservar(self, usuario, vehiculo, numero, inicio, fin):
        if fin <= inicio:
            raise ValueError("Intervalo de reserva inválido")
        self.actualizar(inicio)
        espacio = self._buscar_espacio(numero)
        self._validar_acceso(usuario, vehiculo, espacio)
        if not espacio.esta_disponible():
            raise ValueError("Espacio no disponible")
        for booking in self.__reservas:
            if (booking.estado == "activa"
                    and booking.vehiculo.placa == vehiculo.placa):
                raise ValueError("El vehículo ya tiene reserva")
        codigo = len(self.__reservas) + 1
        booking = Reserva(codigo, usuario, vehiculo, espacio, inicio, fin)
        self.__reservas.append(booking)
        espacio._cambiar_estado("reservado")
        return booking

    def cancelar_reserva(self, codigo):
        for booking in self.__reservas:
            if booking.codigo == codigo:
                booking.finalizar("cancelada")
                booking.espacio._cambiar_estado("disponible")
                return
        raise ValueError("La reserva no existe")

    def registrar_ingreso(self, usuario, vehiculo, numero, momento):
        self.actualizar(momento)
        espacio = self._buscar_espacio(numero)
        self._validar_acceso(usuario, vehiculo, espacio)
        matching = None
        for booking in self.__reservas:
            if booking.estado != "activa":
                continue
            same_plate = booking.vehiculo.placa == vehiculo.placa
            if booking.espacio is espacio or same_plate:
                if (booking.espacio is not espacio or not same_plate
                        or booking.usuario is not usuario
                        or not booking.es_valida(momento)):
                    raise ValueError("Existe una reserva incompatible")
                matching = booking
        if espacio.estado == "ocupado":
            raise ValueError("Espacio ocupado")
        if espacio.estado == "reservado" and matching is None:
            raise ValueError("Espacio reservado")
        codigo = len(self.__registros) + 1
        record = Registro(codigo, usuario, vehiculo, espacio, momento)
        if matching is not None:
            matching.finalizar("utilizada")
        espacio._cambiar_estado("ocupado")
        self.__registros.append(record)
        self.__tarifas_ingreso[codigo] = self.__tarifario.tarifa(vehiculo.tipo)
        return record

    def registrar_salida(self, codigo, momento):
        for record in self.__registros:
            if record.codigo == codigo:
                record.cerrar(momento)
                record.espacio._cambiar_estado("disponible")
                return record.minutos_permanencia()
        raise ValueError("El registro no existe")

    def registrar_incidencia(self, momento, tipo, descripcion,
                        usuario=None, vehiculo=None, numero=None):
        espacio = None if numero is None else self._buscar_espacio(numero)
        codigo = len(self.__incidencias) + 1
        event = Incidencia(codigo, momento, tipo, descripcion,
                         usuario, vehiculo, espacio)
        self.__incidencias.append(event)
        return event

    @property
    def nombre(self):
        return self.__nombre


    @property
    def espacios(self):
        return tuple(self.__espacios)

    @property
    def registros(self):
        return tuple(self.__registros)

    @property
    def reservas(self):
        return tuple(self.__reservas)

    @property
    def incidencias(self):
        return tuple(self.__incidencias)

    @property
    def tarifario(self):
        return self.__tarifario

    @property
    def pagos(self):
        return tuple(self.__pagos)

    def cotizar_salida(self, codigo, momento):
        registro = next((r for r in self.__registros if r.codigo == codigo), None)
        if registro is None:
            raise ValueError("El registro no existe")
        if registro.salida is not None:
            raise ValueError("El registro ya está cerrado")
        return Cotizacion(registro, momento, self.__tarifas_ingreso[codigo])

    def cobrar_salida(self, cotizacion, medio, recibido=None, referencia=""):
        registro = next((r for r in self.__registros
                         if r is cotizacion.registro), None)
        if registro is None:
            raise ValueError("La cotización no pertenece a este estacionamiento")
        actual = self.cotizar_salida(registro.codigo, cotizacion.salida)
        pago = Pago(len(self.__pagos) + 1, actual, medio, recibido, referencia)
        registro.cerrar(actual.salida)
        registro.espacio._cambiar_estado("disponible")
        self.__pagos.append(pago)
        return pago

    def ticket_ingreso(self, registro):
        if not any(r is registro for r in self.__registros):
            raise ValueError("El registro no pertenece a este estacionamiento")
        tarifa = self.__tarifas_ingreso[registro.codigo]
        return (f"\nTICKET DE INGRESO {registro.codigo:06d}\n"
                f"{self.nombre}\nPlaca: {registro.vehiculo.placa}\n"
                f"Vehículo: {registro.vehiculo.tipo}\nEspacio: {registro.espacio.numero}\n"
                f"Ingreso: {registro.entrada:%d/%m/%Y %H:%M:%S}\n"
                f"Tarifa: S/ {tarifa:.2f} por hora iniciada\n"
                "Conserve el número de ticket para la salida.")
