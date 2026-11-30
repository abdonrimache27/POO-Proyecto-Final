# Datos de ejemplo

`estacionamiento_ejemplo.json` contiene información totalmente ficticia para demostrar el sistema:

- 8 propietarios con DNI de prueba y códigos REG-0001 a REG-0008.
- 8 vehículos vinculados, dos por cada tipo, con placas DEM001 a DEM008.
- 20 espacios disponibles y las cuatro tarifas iniciales.
- 4 ingresos finalizados con pagos: efectivo, Yape, Plin y tarjeta de débito.
- 1 reserva cancelada y 1 incidencia de ejemplo.

Los movimientos históricos corresponden al 28 de noviembre de 2026. No hay ingresos abiertos ni reservas activas para evitar cobros acumulados o vencimientos al abrir la demostración. Puede registrar nuevos ingresos con estos propietarios. El siguiente registro tendrá el código REG-0009.

## Probar desde el navegador

Desde la raíz del proyecto, copie el archivo a una carpeta local de pruebas:

```powershell
New-Item -ItemType Directory -Force datos | Out-Null
Copy-Item estacionamiento_ejemplo.json datos/demostracion.json
python src/servidor.py --datos datos/demostracion.json --port 8000
```

Abra http://localhost:8000. El sistema guarda los cambios en `datos/demostracion.json`, sin modificar `datos/estacionamiento.json`. El comando de copia reinicia la demostración: ejecútelo con el servidor detenido y solo si desea descartar cambios anteriores de esa demostración.

## Probar con Tkinter

Desde la raíz del proyecto:

```powershell
python -c "import sys; sys.path.insert(0, 'src'); import tkinter as tk; from interfaz import Aplicacion; raiz = tk.Tk(); Aplicacion(raiz, 'datos/demostracion.json'); raiz.mainloop()"
```

Primero realice la copia indicada arriba. Use una sola modalidad a la vez sobre el archivo de demostración. No sustituya sus datos reales ni publique información personal.
