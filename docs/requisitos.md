# Requisitos del sistema

## Requisitos funcionales

| ID | Requisito | Criterio verificable |
| --- | --- | --- |
| RF01 | Usuarios | Registrar código y DNI únicos, nombre válido y autorización; conservar el formulario ante errores. |
| RF02 | Vehículos | Crear Motocicleta, Mototaxi, Auto o Camioneta con placa única y datos obligatorios. |
| RF03 | Espacios | Gestionar 20 plazas: cinco por tipo; mostrar libres, ocupadas y reservadas. |
| RF04 | Selección compatible | Filtrar por vehículo y usuario al abrir el ingreso o la reserva y al cambiar la selección; excluir cupos ocupados y reservas ajenas. |
| RF05 | Ingresos | Comprobar autorización, tipo, reserva y duplicados; emitir ticket con hora, plaza y tarifa. |
| RF06 | Salida y cobro | Cotizar por hora iniciada con mínimo de una hora; confirmar el pago antes de cerrar el registro y liberar la plaza. |
| RF07 | Medios de pago | Admitir efectivo con vuelto y Yape, Plin, Bipay, crédito o débito con referencia; emitir comprobante interno. |
| RF08 | Reservas | Reservar desde el momento actual entre 1 y 1440 minutos; cancelar, consumir al ingresar o vencer. |
| RF09 | Incidencias | Registrar fecha, tipo y descripción; consultar detalle. |
| RF10 | Persistencia | Guardar automáticamente al refrescar y cerrar; restaurar usuarios, vehículos, autorizaciones y operaciones al abrir. |
| RF11 | Documentos | Consultar tickets y comprobantes y guardarlos como texto cuando el operador lo solicita. |
| RF12 | Consultas | Mostrar registros, autorizaciones, reservas, incidencias, tarifas y comprobantes en tablas. |

## Requisitos no funcionales

| ID | Requisito | Criterio verificable |
| --- | --- | --- |
| RNF01 | Entorno | Python 3.10 o superior con Tkinter; biblioteca estándar para ejecutar el sistema. |
| RNF02 | Usabilidad | Interfaz en español; error específico por campo; conservar los valores introducidos. |
| RNF03 | Integridad | Mantener referencias entre objetos y usar Decimal para los cobros; conservar la tarifa del ingreso. |
| RNF04 | Escritura local | Escribir JSON temporal, vaciar los búferes y reemplazar el archivo destino; informar errores y conservar el archivo anterior si falla el reemplazo. |
| RNF05 | Resguardo | Excluir datos/ del repositorio; no solicitar datos de tarjeta. El JSON local no está cifrado ni equivale a una base multiusuario. |
| RNF06 | Mantenibilidad | Separar interfaz, diseño, validaciones, dominio, cobros y almacenamiento; mantener pruebas automatizadas. |
| RNF07 | Límites | Una instancia de escritorio por archivo; sin autenticación de operadores, sincronización remota ni procesamiento bancario. |

