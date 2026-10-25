"""Composición y delegación; control central de ocupación."""
from events import ParkingRecord, Reservation, Incident


class ParkingSpace:
    def __init__(self, number, zone, allowed_kind):
        if allowed_kind not in ("auto", "moto"):
            raise ValueError("Tipo de espacio inválido")
        self.number = number
        self.zone = zone
        self.allowed_kind = allowed_kind
        self._state = "available"

    @property
    def state(self):
        return self._state

    def is_available(self):
        return self.state == "available"

    def accepts(self, vehicle):
        return self.allowed_kind == vehicle.kind

    def _change_state(self, state):
        # Uso interno: ParkingLot coordina todas las transiciones.
        self._state = state


class ParkingLot:
    """Propietario de los espacios creados con add_space()."""

    def __init__(self, name):
        self.name = name
        self._spaces = []
        self._records = []
        self._reservations = []
        self._incidents = []

    def add_space(self, number, zone, allowed_kind):
        for space in self._spaces:
            if space.number == number:
                raise ValueError("Número de espacio repetido")
        space = ParkingSpace(number, zone, allowed_kind)
        self._spaces.append(space)
        return space

    def _find_space(self, number):
        for space in self._spaces:
            if space.number == number:
                return space
        raise ValueError("El espacio no existe")

    def _validate_access(self, user, vehicle, space):
        if not user.authorized:
            raise ValueError("Usuario no autorizado")
        if not space.accepts(vehicle):
            raise ValueError("Tipo de vehículo incompatible")
        for record in self._records:
            if (record.vehicle.plate == vehicle.plate
                    and record.exited_at is None):
                raise ValueError("El vehículo ya está dentro")

    def refresh(self, when):
        """Libera reservas vencidas al consultar u operar."""
        for booking in self._reservations:
            if booking.status == "active" and when >= booking.end:
                booking.finish("expired")
                booking.space._change_state("available")

    def available_count(self, when):
        self.refresh(when)
        return sum(s.is_available() for s in self._spaces)

    def reserve(self, user, vehicle, number, start, end):
        if end <= start:
            raise ValueError("Intervalo de reserva inválido")
        self.refresh(start)
        space = self._find_space(number)
        self._validate_access(user, vehicle, space)
        if not space.is_available():
            raise ValueError("Espacio no disponible")
        for booking in self._reservations:
            if (booking.status == "active"
                    and booking.vehicle.plate == vehicle.plate):
                raise ValueError("El vehículo ya tiene reserva")
        code = len(self._reservations) + 1
        booking = Reservation(code, user, vehicle, space, start, end)
        self._reservations.append(booking)
        space._change_state("reserved")
        return booking

    def cancel_reservation(self, code):
        for booking in self._reservations:
            if booking.code == code:
                booking.finish("cancelled")
                booking.space._change_state("available")
                return
        raise ValueError("La reserva no existe")

    def check_in(self, user, vehicle, number, when):
        self.refresh(when)
        space = self._find_space(number)
        self._validate_access(user, vehicle, space)
        matching = None
        for booking in self._reservations:
            if booking.status != "active":
                continue
            same_plate = booking.vehicle.plate == vehicle.plate
            if booking.space is space or same_plate:
                if (booking.space is not space or not same_plate
                        or booking.user is not user
                        or not booking.is_valid(when)):
                    raise ValueError("Existe una reserva incompatible")
                matching = booking
        if space.state == "occupied":
            raise ValueError("Espacio ocupado")
        if space.state == "reserved" and matching is None:
            raise ValueError("Espacio reservado")
        code = len(self._records) + 1
        record = ParkingRecord(code, user, vehicle, space, when)
        if matching is not None:
            matching.finish("used")
        space._change_state("occupied")
        self._records.append(record)
        return record

    def check_out(self, code, when):
        for record in self._records:
            if record.code == code:
                record.close(when)
                record.space._change_state("available")
                return record.duration_minutes()
        raise ValueError("El registro no existe")

    def report_incident(self, when, kind, description,
                        user=None, vehicle=None, number=None):
        space = None if number is None else self._find_space(number)
        code = len(self._incidents) + 1
        event = Incident(code, when, kind, description,
                         user, vehicle, space)
        self._incidents.append(event)
        return event
