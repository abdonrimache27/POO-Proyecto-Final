# Trabajo final de POO

Sistema de estacionamiento por consola. Ejecutar desde esta carpeta:

```powershell
python src/principal.py
```

Requiere Python 3.10 o superior, sin paquetes externos. En Windows también
puede utilizarse `py src/principal.py`.

Registre un usuario y un vehículo; consulte las plazas y registre el ingreso.
El programa genera un ticket con número, placa, tipo, plaza, hora de ingreso
y tarifa. Para la salida ingrese el número del ticket, revise el importe,
elija el medio de pago y confirme. El comprobante se muestra en pantalla y
puede consultarse nuevamente en la opción 13 durante la sesión.

## Tarifario de ejemplo

| Vehículo | Soles por hora iniciada |
| --- | ---: |
| Motocicleta | 2.00 |
| Mototaxi | 3.00 |
| Auto | 5.00 |
| Camioneta | 7.00 |

Son valores de ejemplo configurables en Tarifario. Se cobra una hora mínima
y toda fracción adicional cuenta como una hora. Exactamente 60 minutos es
una hora; 60 minutos y un segundo son dos horas. La tarifa del ingreso queda
conservada aunque se cambie el tarifario. La hora de salida se fija al iniciar
el cobro; cancelar deja el vehículo dentro y permite cotizar de nuevo.

## Pagos

Se admiten efectivo, Yape, Plin, Bipay, tarjeta de crédito y tarjeta de débito.
En efectivo se valida el importe recibido y se calcula el vuelto. En los otros
medios se solicita una referencia y el operador confirma la operación.
No se solicitan números de tarjeta, claves ni códigos de seguridad.
El programa registra el pago declarado por el operador; no procesa transferencias
ni se conecta a bancos o billeteras. El comprobante es interno, sin valor tributario.

## Entradas y operación

El formulario pide únicamente DNI y vuelve a solicitarlo si el formato es
incorrecto o ya fue registrado. Conserva los datos previamente ingresados.
Se validan también nombres, códigos, placas y campos obligatorios. En los campos
que admiten reintentos puede escribir `/cancelar` para volver al menú.

Se crean 20 plazas: A01–A05 para autos, M01–M05 para motocicletas,
T01–T05 para mototaxis y C01–C05 para camionetas. Las reservas son inmediatas. No se permite un ingreso duplicado
o incompatible. El pago confirmado libera la plaza; una cancelación no la libera.
Los datos, tickets y pagos se conservan únicamente durante la sesión.

## Archivos principales

- `personas.py`: usuarios y operador.
- `vehiculo.py`: Vehiculo, Motocicleta, Mototaxi, Auto y Camioneta.
- `eventos.py`: registros, reservas e incidencias.
- `estacionamiento.py`: plazas, ingresos, salidas y pagos.
- `cobros.py`: Tarifario, Cotizacion y Pago.
- `validaciones.py`: comprobaciones de entrada.
- `principal.py`: menú.

## Pruebas

```powershell
$env:PYTHONPATH="src"
python -m unittest discover -s tests -v
```

Se incluyen 28 pruebas en test_sistema.py, test_validaciones.py y test_cobros.py.
El Word y el UML publicados previamente requieren sincronización con esta
ampliación de tarifas y pagos.

En Linux/macOS: `PYTHONPATH=src python3 -m unittest discover -s tests -v`.
