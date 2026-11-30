# Estacionamiento

Sistema de estacionamiento en Python con interfaz Tkinter, interfaz web compartida y módulos en español.

## Acceso compartido por navegador

Un solo equipo ejecuta desde la raíz del proyecto:

```powershell
python src/servidor.py --host 0.0.0.0 --port 8000 --datos datos/pruebas_clase.json
```

En ese equipo abra `http://localhost:8000`. Los compañeros usan `http://IP-DEL-SERVIDOR:8000`
en la misma red. Obtenga la IPv4 con `ipconfig`. Solo el servidor necesita Python.
Los cambios confirmados se guardan en un único JSON y la vista se actualiza cada tres segundos.
El servidor coordina solicitudes con RLock y revierte el estado si falla una operación.
Las cotizaciones vencen a los 60 segundos. Las reservas comienzan inmediatamente.
No abra Tkinter, consola u otro servidor sobre el mismo archivo mientras esté funcionando.

Esta modalidad es para una red local de confianza con datos ficticios. Todos pueden operar;
no hay autenticación ni roles. No es un despliegue público de internet ni de producción.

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

Las entradas de escritorio guardan y recuperan `datos/estacionamiento.json` automáticamente.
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

1. En Usuarios y vehículos (Tkinter) o Usuarios (web) registre nombre completo, DNI, placa y datos del vehículo. El código REG-0001 se genera automáticamente.
2. En Ingresos y salidas seleccione al usuario: su placa se selecciona automáticamente y solo se ofrecen espacios compatibles. Si ya está dentro o no hay cupos, se informa el motivo.
3. Consulte el ticket con su hora de entrada y tarifa.
4. Seleccione el ingreso para cobrar; revise el total, elija el medio y confirme.
5. Consulte el comprobante, cierre y vuelva a abrir para verificar la recuperación.

Hay cinco plazas por categoría, veinte en total. Las tarifas iniciales por hora
iniciada son: motocicleta S/ 2, mototaxi S/ 3, auto S/ 5 y camioneta S/ 7.
Se cobra al menos una hora. La tarifa vigente al ingreso se conserva.

Se admiten efectivo con vuelto, Yape, Plin, Bipay y tarjeta de crédito o débito.
Los medios electrónicos requieren referencia y verificación manual del operador.
El sistema registra pagos; no realiza transferencias. El comprobante es interno.

La placa admite exactamente seis letras o números, sin guiones. El DNI conserva sus ocho dígitos y validaciones. En las salidas se muestran placa y propietario.

Los archivos anteriores se conservan. Si un vehículo no tiene propietario guardado, use **Vincular datos anteriores**; el sistema no adivina esa relación. La consola conserva su flujo anterior de registro separado; el registro conjunto corresponde a Tkinter y web.

## Organización

- `registro.py`: registro conjunto, código automático y asociación del propietario.
- `servidor.py` y `web.html`: acceso compartido por navegador.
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
La revisión actual pasó 55 pruebas. El informe y los diagramas están en docs/reports y docs/diagrams.

El registro conjunto solicita nombre completo, DNI, placa, tipo y marca. Modelo y color no se solicitan; sus datos anteriores se conservan. En registros nuevos se guardan como No especificado para mantener compatible el formato JSON.
