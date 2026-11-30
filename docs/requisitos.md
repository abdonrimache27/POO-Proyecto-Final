# Requisitos del sistema

## Requisitos funcionales

| ID | Requisito | Criterio verificable |
| --- | --- | --- |
| RF01 | Registro conjunto | Registrar propietario y vehículo juntos, validar nombre y DNI y generar un código consecutivo automático. |
| RF02 | Vehículo y propietario | Aceptar placa única de seis letras o números; asociar el vehículo al propietario y conservar el vínculo en JSON. |
| RF03 | Espacios | Gestionar 20 plazas: cinco por tipo; mostrar libres, ocupadas y reservadas. |
| RF04 | Selección automática | Seleccionar la placa del usuario y mostrar solo plazas compatibles; informar falta de cupos o usuario ya dentro. |
| RF05 | Ingresos | Comprobar propietario, autorización, tipo, reserva y duplicados; emitir ticket con propietario, placa, hora y tarifa. |
| RF06 | Salida y cobro | Mostrar nombre y placa; cotizar por hora iniciada y confirmar el pago antes de cerrar y liberar la plaza. |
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
| RNF07 | Límites | Un proceso por archivo JSON. La web admite varios navegadores en una red local; no incluye autenticación ni sincronización bancaria. |

El nuevo registro en Tkinter y web pide nombre completo, DNI, placa, tipo y marca. Modelo y color se conservan únicamente para compatibilidad con datos anteriores.
