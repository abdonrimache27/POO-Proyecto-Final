# Modelo UML del trabajo final de POO

Nombres del código en inglés. `#` indica uso interno por convención; `+`, acceso público.
Los constructores se consultan en los archivos fuente. Las propiedades no duplican el estado.

```mermaid
classDiagram
class Person {
    <<abstract>>
    +document
    +full_name property
    +describe_role()*
    +display_info()
}
class User {
    +user_code
    +authorized property
    +describe_role()
    +display_info()
}
class Operator {
    +employee_code
    +describe_role()
    +display_info()
}
class UserOperator {
    +user_code
    +employee_code
    +authorized
    +describe_role()
}
class Vehicle {
    #_plate
    +brand
    +model
    +color
    +plate property
    +kind property
}
class ParkingRecord {
    +code
    +user
    +vehicle
    +space
    +entered_at
    #_exited_at
    +exited_at property
    +close(when)
    +duration_minutes()
}
class Reservation {
    +code
    +user
    +vehicle
    +space
    +start
    +end
    #_status
    +status property
    +is_valid(when)
    +finish(status)
}
class Incident {
    +code
    +when
    +kind
    +description
    +user
    +vehicle
    +space
    +detail()
}
class ParkingSpace {
    +number
    +zone
    +allowed_kind
    #_state
    +state property
    +is_available()
    +accepts(vehicle)
    #_change_state(state)
}
class ParkingLot {
    +name
    #_spaces
    #_records
    #_reservations
    #_incidents
    +add_space(number, zone, allowed_kind)
    #_find_space(number)
    #_validate_access(user, vehicle, space)
    +refresh(when)
    +available_count(when)
    +reserve(user, vehicle, number, start, end)
    +cancel_reservation(code)
    +check_in(user, vehicle, number, when)
    +check_out(code, when)
    +report_incident(when, kind, description, user, vehicle, number)
}
Person <|-- User
Person <|-- Operator
User <|-- UserOperator
Operator <|-- UserOperator
ParkingLot "1" *-- "0..*" ParkingSpace : crea
ParkingLot "1" --> "0..*" ParkingRecord : registra
ParkingLot "1" --> "0..*" Reservation : administra
ParkingLot "1" --> "0..*" Incident : registra
ParkingRecord "0..*" --> "1" User
ParkingRecord "0..*" --> "1" Vehicle
ParkingRecord "0..*" --> "1" ParkingSpace
Reservation "0..*" --> "1" User
Reservation "0..*" --> "1" Vehicle
Reservation "0..*" --> "1" ParkingSpace
Incident "0..*" --> "0..1" User
Incident "0..*" --> "0..1" Vehicle
Incident "0..*" --> "0..1" ParkingSpace
```

## Correspondencia con el UML inicial

| Original | Implementación |
| --- | --- |
| Usuario | User |
| Vehiculo | Vehicle |
| EspacioEstacionamiento | ParkingSpace |
| RegistroEstacionamiento | ParkingRecord |
| Reserva | Reservation |
| Incidencia | Incident |

Person, Operator, UserOperator y ParkingLot son ampliaciones del modelo.
La composición de ParkingLot expresa pertenencia de los espacios al modelo; Python no garantiza destrucción inmediata si existen otras referencias.
Los vínculos de registros, reservas e incidencias con personas, vehículos y espacios son asociaciones.
No se añade una asociación de propiedad Usuario–Vehículo: una persona puede usar un vehículo prestado.
