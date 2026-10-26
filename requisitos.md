# Requisitos del sistema de estacionamiento

El operador representa a quien registra las operaciones; el usuario es la persona vinculada al vehículo, al ingreso y a la reserva. En esta implementación las acciones se invocan desde main.py o las pruebas, sin menú interactivo ni acceso independiente por rol. Los requisitos siguientes delimitan la versión documentada y permiten comprobar su correspondencia con el diseño y el código.

## Requisitos funcionales

| ID | Requisito | Criterio de aceptación y correspondencia |
| --- | --- | --- |
| RF01 | Representar usuarios y vehículos con sus datos y autorización de ingreso. | User y Vehicle: rechazar nombre o placa vacíos; admitir solo auto o moto y autorización booleana. |
| RF02 | Crear espacios con número único, zona y tipo de vehículo permitido. | ParkingLot.add_space: iniciar disponible y rechazar un número repetido o un tipo inválido. |
| RF03 | Consultar la cantidad de espacios disponibles en una fecha y hora dadas. | available_count: excluir espacios ocupados o reservados y liberar primero las reservas vencidas. |
| RF04 | Registrar el ingreso con usuario, vehículo, espacio y hora. | check_in: ocupar la plaza y abrir un registro. Rechazar usuario no autorizado, tipo incompatible, ingreso duplicado o reserva incompatible. |
| RF05 | Registrar la salida y calcular la permanencia en minutos. | check_out: cerrar el registro y liberar la plaza. Rechazar una salida anterior al ingreso o un registro ya cerrado. |
| RF06 | Reservar inmediatamente una plaza disponible para un usuario y vehículo. | reserve: exigir end > start y marcar la plaza reservada. Impedir dos reservas activas por placa; el ingreso compatible consume la reserva. |
| RF07 | Cancelar reservas activas y liberar las vencidas. | cancel_reservation y refresh: liberar la plaza; al llegar a end, cambiar la reserva activa a expired. La actualización ocurre al consultar u operar. |
| RF08 | Registrar incidencias con fecha, tipo, descripción y referencias opcionales. | report_incident e Incident.detail: exigir descripción no vacía, conservar el evento y permitir incidencias generales sin usuario, vehículo ni espacio. |

## Requisitos no funcionales

| ID | Atributo de calidad | Criterio de verificación |
| --- | --- | --- |
| RNF01 | Mantenibilidad y organización | Separar personas, vehículos, eventos y coordinación en módulos. El UML y las seis tablas de código deben coincidir con los archivos Python; comprobar por revisión y comparación. |
| RNF02 | Fiabilidad de las validaciones | Una asignación inválida a una propiedad validada debe conservar el valor anterior; una salida con hora inválida debe mantener el registro abierto y la plaza ocupada. Verificar con las pruebas correspondientes. |
| RNF03 | Verificabilidad y reproducibilidad | La demostración debe usar datos y horas fijas. python main.py debe coincidir con demo_output.txt y python -m unittest -v debe completar las once pruebas sin fallos. |
| RNF04 | Dependencias y ejecución local | El programa debe usar Python 3.10 o superior y solo su biblioteca estándar. Verificar imports y ejecución sin instalar paquetes externos; no se declara una certificación en todos los sistemas operativos. |
| RNF05 | Comprensibilidad de uso académico | El README debe explicar cómo ejecutar la demostración y las pruebas. Los errores de validación deben describir su causa en español; el informe debe incluir código legible con líneas numeradas. |
| RNF06 | Uso de datos de demostración | Los ejemplos y las pruebas deben emplear identidades ficticias y no incluir contraseñas ni credenciales. Revisar los datos publicados; este requisito no equivale a un mecanismo de autenticación. |

## Alcance y condiciones de operación

Las operaciones usan datos en memoria, fechas datetime sin zona horaria y orden cronológico. Las reservas son inmediatas y reutilizan la misma instancia de User. No se incluyen persistencia, cobros, autenticación, concurrencia, reservas futuras ni interfaz gráfica. No se han establecido ni medido compromisos de tiempo de respuesta o disponibilidad continua.

## Evidencias de verificación

Los requisitos se verifican mediante inspección del modelo y el código, la demostración y las once pruebas existentes. Las pruebas automatizadas cubren escenarios seleccionados; no sustituyen todos los criterios de aceptación ni acreditan uso productivo.
