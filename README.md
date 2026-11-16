# Trabajo final de POO

Sistema de estacionamiento por consola.

Desde esta carpeta ejecutar:

```powershell
python principal.py
```

Si Windows usa el lanzador de Python, ejecutar `py principal.py`.
Requiere Python 3.10 o superior. No necesita instalar paquetes.

Primero registre un usuario y un vehículo. Consulte los espacios y registre un
 ingreso o una reserva con sus códigos. Para registrar la salida use el número
 de registro que mostró el ingreso. Las reservas son inmediatas.

Los datos se conservan durante la sesión y se eliminan al cerrar el programa.
La permanencia se expresa en minutos completos. No se realizan cobros.

Para verificar el programa:

```powershell
python -m unittest -v
```

## Archivos

- `personas.py`: personas y roles.
- `vehiculo.py`: datos del vehículo.
- `eventos.py`: registros, reservas e incidencias.
- `estacionamiento.py`: plazas y operaciones.
- `principal.py`: menú del sistema.
- `test_sistema.py`: pruebas automatizadas.

## Documentación

- [Modelo UML](uml.md).
- [Requisitos](requisitos.md).
- [Informe del trabajo final](Trabajo_Final_POO_Estacionamiento.docx).

El menú inicia con dos plazas para autos y una para moto. Permite registrar usuarios y vehículos, consultar disponibilidad, reservar, registrar ingresos y salidas, cambiar autorizaciones y registrar incidencias generales.

El repositorio es privado; el docente necesita acceso para consultar los archivos.
