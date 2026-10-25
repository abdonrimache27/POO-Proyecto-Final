"""Registros que guardan referencias a otros objetos."""


class ParkingRecord:
    def __init__(self, code, user, vehicle, space, entered_at):
        self.code = code
        self.user = user
        self.vehicle = vehicle
        self.space = space
        self.entered_at = entered_at
        self._exited_at = None

    @property
    def exited_at(self):
        return self._exited_at

    def close(self, when):
        if self.exited_at is not None:
            raise ValueError("El registro ya está cerrado")
        if when < self.entered_at:
            raise ValueError("La salida precede al ingreso")
        self._exited_at = when

    def duration_minutes(self):
        if self.exited_at is None:
            raise ValueError("Primero registre la salida")
        delta = self.exited_at - self.entered_at
        return int(delta.total_seconds() // 60)


class Reservation:
    """Reserva inmediata: retiene el espacio hasta end."""

    def __init__(self, code, user, vehicle, space, start, end):
        if end <= start:
            raise ValueError("El fin debe ser posterior al inicio")
        self.code = code
        self.user = user
        self.vehicle = vehicle
        self.space = space
        self.start = start
        self.end = end
        self._status = "active"

    @property
    def status(self):
        return self._status

    def is_valid(self, when):
        return (self.status == "active"
                and self.start <= when < self.end)

    def finish(self, status):
        if self.status != "active":
            raise ValueError("La reserva ya terminó")
        if status not in ("used", "cancelled", "expired"):
            raise ValueError("Estado de cierre inválido")
        self._status = status


class Incident:
    """Las referencias son opcionales: el evento puede ser general."""

    def __init__(self, code, when, kind, description,
                 user=None, vehicle=None, space=None):
        if not description.strip():
            raise ValueError("Describa la incidencia")
        self.code = code
        self.when = when
        self.kind = kind
        self.description = description
        self.user = user
        self.vehicle = vehicle
        self.space = space

    def detail(self):
        return f"{self.code} | {self.kind}: {self.description}"
