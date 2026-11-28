# Trabajo final de POO

Sistema de estacionamiento en Python con interfaz Tkinter y módulos en español.

## Ejecutar

Requiere Python 3.10 o superior con Tkinter. No necesita paquetes externos.
Desde esta carpeta:

```powershell
python src/interfaz.py
```

En Windows también sirve `py src/interfaz.py`. Para usar el menú de consola:

```powershell
python src/principal.py
```

## Guardado de datos

Ambas versiones guardan y recuperan `datos/estacionamiento.json` automáticamente.
La carpeta se crea junto a `src`; no depende de la ubicación de la terminal.
Se conservan usuarios, vehículos, autorizaciones, plazas, ingresos, reservas,
incidencias, tarifas y pagos. El DNI se guarda como texto para conservar ceros iniciales.

Al actualizar una versión anterior, copie su carpeta `datos` junto a `src` con el
programa cerrado. Si antes no existía un archivo JSON, los datos de aquella sesión
no se pueden recuperar después de cerrarla. No ejecute consola e interfaz al mismo
tiempo sobre el mismo archivo. Para respaldar, copie `datos` con el programa cerrado.

Un archivo dañado se conserva y se informa el error. La escritura usa un archivo
temporal y reemplaza el destino solo cuando termina. El JSON de usuarios no se
incluye en el repositorio ni en el paquete de entrega.

## Uso

1. Registre un usuario y un vehículo.
2. Registre el ingreso; solo se ofrecen espacios compatibles y elegibles.
3. Consulte el ticket con su hora de entrada y tarifa.
4. Seleccione el ingreso para cobrar; revise el total, elija el medio y confirme.
5. Consulte el comprobante, cierre y vuelva a abrir para verificar la recuperación.

Hay cinco plazas por categoría, veinte en total. Las tarifas iniciales por hora
iniciada son: motocicleta S/ 2, mototaxi S/ 3, auto S/ 5 y camioneta S/ 7.
Se cobra al menos una hora. La tarifa vigente al ingreso se conserva.

Se admiten efectivo con vuelto, Yape, Plin, Bipay y tarjeta de crédito o débito.
Los medios electrónicos requieren referencia y verificación manual del operador.
El sistema registra pagos; no realiza transferencias. El comprobante es interno.

## Organización

- `personas.py` y `vehiculo.py`: entidades y conversión a diccionarios.
- `estacionamiento.py` y `eventos.py`: plazas, registros, reservas e incidencias.
- `cobros.py`: tarifas, cotizaciones y pagos.
- `validaciones.py` y `errores.py`: validación y errores del sistema.
- `almacenamiento.py`: archivo JSON y recuperación de objetos.
- `interfaz.py` y `diseno.py`: ventanas, formularios y panel.
- `principal.py`: menú de consola.

## Pruebas

```powershell
$env:PYTHONPATH="src"
python -m unittest discover -s tests -v
```

Las pruebas usan archivos temporales. Las pruebas gráficas requieren una pantalla.
Los casos de uso y las clases de persistencia se describen en `docs/diseno_actual.md`.
El informe Word anterior se mantiene separado y corresponde a la versión anterior
a esta revisión del código.
