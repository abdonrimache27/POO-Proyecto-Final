"""Vehículo: clase concreta y propiedad validada."""


class Vehicle:
    def __init__(self, plate, brand, model, color, kind):
        if not isinstance(plate, str) or not plate.strip():
            raise ValueError("La placa es obligatoria")
        self._plate = plate.strip().upper()
        self.brand = brand
        self.model = model
        self.color = color
        self.kind = kind

    @property
    def plate(self):
        """Identidad de solo lectura para evitar duplicados."""
        return self._plate

    @property
    def kind(self):
        return self._kind

    @kind.setter
    def kind(self, value):
        if value not in ("auto", "moto"):
            raise ValueError("Tipo permitido: auto o moto")
        self._kind = value
