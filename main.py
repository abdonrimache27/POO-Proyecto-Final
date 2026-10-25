"""Demostración reproducible. Ejecutar: python main.py"""
from datetime import datetime, timedelta
from people import User, Operator, UserOperator
from vehicle import Vehicle
from parking import ParkingLot


def main():
    # A1. Crear objetos con datos ficticios.
    user = User("Ana Demo", "DOC-DEMO-01", "U001")
    dual = UserOperator("Alex Demo", "DOC-DEMO-02",
                        "U002", "OP002")
    car = Vehicle("DEM-001", "Marca demo", "Modelo demo",
                  "azul", "auto")
    lot = ParkingLot("Estacionamiento UNSCH")
    space = lot.add_space("A01", "Zona A", "auto")
    lot.add_space("M01", "Zona M", "moto")

    # A2. Observar la herencia múltiple y el MRO.
    print("=== HERENCIA Y MRO ===")
    dual.display_info()
    print(" -> ".join(cls.__name__ for cls in UserOperator.__mro__))
    print("Es usuario:", isinstance(dual, User))
    print("Es operador:", isinstance(dual, Operator))

    # A3. Composición: el estacionamiento contiene espacios.
    print("=== COMPOSICIÓN ===")
    print("El estacionamiento es un espacio:",
          isinstance(lot, type(space)))
    now = datetime(2026, 10, 25, 8, 0)
    print("Disponibles:", lot.available_count(now))

    # A4. Reservar, ingresar y registrar una incidencia.
    booking = lot.reserve(user, car, "A01", now,
                          now + timedelta(minutes=30))
    print("Reserva:", booking.code, space.state)
    record = lot.check_in(user, car, "A01",
                          now + timedelta(minutes=10))
    print("Ingreso:", record.code, space.state, booking.status)
    event = lot.report_incident(now + timedelta(minutes=20),
                                "observación", "Señal deteriorada",
                                number="A01")
    print(event.detail())

    # A5. Cerrar el registro y comprobar la liberación.
    minutes = lot.check_out(record.code,
                            now + timedelta(minutes=100))
    print("Permanencia en minutos:", minutes)
    print("Estado final:", space.state)
    print("Disponibles:", lot.available_count(
        now + timedelta(minutes=100)))


if __name__ == "__main__":
    main()
