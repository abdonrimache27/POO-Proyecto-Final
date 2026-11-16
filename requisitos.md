# Requisitos del sistema de estacionamiento

El sistema se utiliza mediante el menú de principal.py.

## Requisitos funcionales

| ID | Requisito | Criterio de verificación |
| --- | --- | --- |
| RF01 | Registrar usuarios y vehículos desde el menú. | Rechazar códigos de usuario vacíos o repetidos, placas vacías o repetidas y tipos distintos de auto o moto. Permitir cambiar la autorización con s o n. |
| RF02 | Disponer de plazas identificadas por número y tipo. | El menú crea A01 y A02 para autos y M01 para moto. agregar_espacio impide números repetidos y tipos inválidos. |
| RF03 | Consultar la cantidad de espacios disponibles en una fecha y hora dadas. | contar_disponibles: excluir espacios ocupados o reservados y liberar primero las reservas vencidas. |
| RF04 | Registrar el ingreso con usuario, vehículo, espacio y hora. | registrar_ingreso: ocupar la plaza y abrir un registro. Rechazar usuario no autorizado, tipo incompatible, ingreso duplicado o reserva incompatible. |
| RF05 | Registrar la salida y calcular la permanencia en minutos. | registrar_salida: cerrar el registro y liberar la plaza. Rechazar una salida anterior al ingreso o un registro ya cerrado. |
| RF06 | Reservar inmediatamente una plaza disponible para un usuario y vehículo. | reservar: exigir fin > inicio y marcar la plaza reservada. Impedir dos reservas activas por placa; el ingreso compatible consume la reserva. |
| RF07 | Cancelar reservas activas y liberar las vencidas. | cancelar_reserva y actualizar: liberar la plaza; al llegar a fin, cambiar la reserva activa a vencida. La actualización ocurre al consultar u operar. |
| RF08 | Registrar incidencias con fecha, tipo, descripción y referencias opcionales. | registrar_incidencia e Incidencia.detalle: exigir descripción no vacía, conservar el evento y permitir incidencias generales sin usuario, vehículo ni espacio. |

## Requisitos no funcionales

| ID | Requisito | Criterio de verificación |
| --- | --- | --- |
| RNF01 | Mantenibilidad y organización | Separar personas, vehículos, eventos y coordinación en módulos. El UML y las seis tablas de código deben coincidir con los archivos Python; comprobar por revisión y comparación. |
| RNF02 | Fiabilidad de las validaciones | Una asignación inválida a una propiedad validada debe conservar el valor anterior; una salida con hora inválida debe mantener el registro abierto y la plaza ocupada. Verificar con las pruebas correspondientes. |
| RNF03 | Verificabilidad y reproducibilidad | Las pruebas automatizadas deben usar datos y horas fijas. El menú usa el reloj local. python principal.py debe permitir completar el recorrido documentado y python -m unittest -v debe completar las once pruebas sin fallos. |
| RNF04 | Dependencias y ejecución local | El programa debe usar Python 3.10 o superior y solo su biblioteca estándar. Verificar imports y ejecución sin instalar paquetes externos; no se declara una certificación en todos los sistemas operativos. |
| RNF05 | Comprensibilidad de uso académico | LEEME.md debe indicar python principal.py y cómo ejecutar las pruebas. Las opciones y los mensajes de validación del menú deben estar en español. |
| RNF06 | Uso de datos de demostración | Los ejemplos y las pruebas deben emplear identidades ficticias y no incluir contraseñas ni credenciales. Revisar los datos publicados; este requisito no equivale a un mecanismo de autenticación. |

Los datos permanecen en memoria durante la sesión. No se incluyen cobros, autenticación, reservas futuras ni operación concurrente.
