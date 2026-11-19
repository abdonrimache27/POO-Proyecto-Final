# Trabajo final de POO

Sistema de estacionamiento con interfaz gráfica Tkinter. Ejecutar desde esta carpeta:

```powershell
python src/interfaz.py
```

Requiere Python 3.10 o superior, sin paquetes externos. En Windows también
puede utilizarse `py src/interfaz.py`.

Registre un usuario y un vehículo; consulte las plazas y registre el ingreso.
El programa genera un ticket con número, placa, tipo, plaza, hora de ingreso
y tarifa. Para la salida ingrese el número del ticket, revise el importe,
elija el medio de pago y confirme. El comprobante se muestra en pantalla y
puede consultarse nuevamente en la sección Comprobantes durante la sesión.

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
Se validan también nombres, códigos, placas y campos obligatorios.
El botón Cancelar cierra el formulario sin registrar la operación.

Se crean 20 plazas: A01–A05 para autos, M01–M05 para motocicletas,
T01–T05 para mototaxis y C01–C05 para camionetas. Las reservas son inmediatas. No se permite un ingreso duplicado
o incompatible. El pago confirmado libera la plaza; una cancelación no la libera.
La interfaz guarda automáticamente los datos, tickets y pagos en un archivo local.

## Archivos principales

- `personas.py`: usuarios y operador.
- `vehiculo.py`: Vehiculo, Motocicleta, Mototaxi, Auto y Camioneta.
- `eventos.py`: registros, reservas e incidencias.
- `estacionamiento.py`: plazas, ingresos, salidas y pagos.
- `cobros.py`: Tarifario, Cotizacion y Pago.
- `validaciones.py`: comprobaciones de entrada.
- `principal.py`: menú.
- `interfaz.py`: aplicación gráfica y formularios Tkinter.
- `diseno.py`: diseño y colores del panel.

## Pruebas

```powershell
$env:PYTHONPATH="src"
python -m unittest discover -s tests -v
```

Se incluyen pruebas de las clases, validaciones, cobros y formularios gráficos.
Las pruebas gráficas requieren Tkinter y una pantalla disponible; en entornos
sin pantalla se omiten automáticamente.
El Word y el UML publicados previamente requieren sincronización con esta
ampliación de tarifas y pagos.

En Linux/macOS: `PYTHONPATH=src python3 -m unittest discover -s tests -v`.


## Interfaz gráfica con Tkinter

Desde la carpeta principal del proyecto:

```bash
python src/interfaz.py
```

En Windows también puede utilizar `py src/interfaz.py`. Se requiere Python 3
con Tkinter (incluido en el instalador habitual de Python para Windows).
La interfaz no requiere instalar paquetes adicionales.

El panel muestra 20 espacios, cinco por tipo de vehículo, con sus estados en
tiempo real. Las secciones permiten registrar usuarios y vehículos, emitir
tickets de ingreso, cobrar y registrar salidas, reservar o cancelar espacios,
registrar incidencias, consultar tarifas y guardar tickets y comprobantes en
archivos de texto. Para cobrar, seleccione un registro de ingreso en la tabla.
Los formularios conservan los datos cuando hay errores de validación.

Los datos se guardan automáticamente y se recuperan al abrir el programa. Los pagos
digitales se registran después de la verificación manual del operador; no hay
conexión con entidades financieras. Los comprobantes son internos y sin valor
tributario. Los informes y diagramas anteriores están pendientes de actualizar
para reflejar la interfaz gráfica.

La versión de consola sigue disponible con `python src/principal.py`.

## Guardado automático

La interfaz almacena usuarios, vehículos, autorizaciones, espacios, ingresos,
reservas, incidencias, tarifas y comprobantes en `datos/estacionamiento.json`.
La carpeta se crea automáticamente junto a `src`, independientemente de la
carpeta desde la cual se ejecute Python. No se necesitan paquetes adicionales.
La versión de consola conserva su funcionamiento en memoria.

Conserve la carpeta `datos` al actualizar o trasladar el proyecto; puede copiarla
con el programa cerrado para hacer un respaldo. El archivo es local y no se
publica en GitHub. Si no se puede guardar, la aplicación muestra el error; si
el archivo no se puede leer al iniciar, lo conserva y detiene la apertura.
