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
