# Trabajo final de POO

## Sistema de gestión de estacionamiento

Proyecto del curso Programación Orientada a Objetos IS-282 de la UNSCH.
Sistema académico que registra ingresos, salidas, reservas inmediatas e incidencias.

## Ejecutar

Requiere Python 3.10 o superior. No requiere paquetes externos.

```bash
python main.py
python -m unittest -v
```

Ejecutar ambos comandos desde la carpeta del proyecto. La demostración usa
datos ficticios y horas fijas para que el resultado sea reproducible.
La salida esperada está en `demo_output.txt`.

## Requisitos del sistema

La base del diseño está en [Requisitos funcionales y no funcionales](requisitos.md).
Incluye ocho requisitos funcionales, seis no funcionales y sus criterios de verificación,
con el alcance y las condiciones de operación de esta implementación.

## Organización

- `people.py`: personas, contrato abstracto y jerarquía de roles.
- `vehicle.py`: vehículo, placa y tipo permitido.
- `events.py`: registro, reserva e incidencia.
- `parking.py`: espacios y coordinación del estacionamiento.
- `main.py`: demostración por actividades A1 a A5.
- `test_project.py`: pruebas de integración y de reglas del modelo.
- `uml.md`: modelo UML completo en Mermaid y correspondencia de nombres.
- `uml_roles.png`, `uml_spaces.png`, `uml_events.png`: vistas del modelo.
- `Trabajo_Final_POO_Estacionamiento.docx`: informe y código completo numerado.

Los identificadores están en inglés; los comentarios y la explicación están en español. Las clases originales se conservan como
`User`, `Vehicle`, `ParkingSpace`, `ParkingRecord`, `Reservation` e `Incident`.

## Aportes al UML

1. `Person` evita repetir el nombre y documento y define un contrato abstracto.
2. `Operator` representa al trabajador; `UserOperator` combina los dos roles.
   Es un ejemplo académico de herencia múltiple. No es un sistema de permisos.
3. `ParkingLot` centraliza las operaciones para que la ocupación y los registros
   se actualicen juntos. Crea los espacios: relación de composición del modelo.

El MRO es `UserOperator -> User -> Operator -> Person -> ABC -> object`.
El constructor del rol doble inicializa `Person` una sola vez; `display_info()` sí coopera mediante `super()`.

## Reglas y alcance del sistema

- Un vehículo puede tener solo un ingreso abierto y una reserva activa en el
  mismo estacionamiento. La comparación de placas normaliza mayúsculas.
- Solo se admiten `auto` y `moto`, en un espacio compatible.
- Las reservas son **inmediatas**: `start` es el momento de la operación.
  No hay agenda de reservas futuras. El intervalo es `[start, end)`.
- Usar fechas `datetime` sin zona horaria y operaciones en orden cronológico.
  La aplicación llamante suministra la hora; no se implementa un reloj global.
- Las reservas vencidas se liberan en `refresh()`, antes de consultas o ingresos.
  No hay un proceso automático en segundo plano.
- Para ingresar con una reserva se reutiliza la misma instancia de `User` y
  una placa coincidente. Aún no existe un catálogo persistente de usuarios.
- Operar mediante `ParkingLot`; no cambiar sus listas ni llamar métodos
  internos. Python no impone privacidad absoluta al prefijo `_`.
- Los modelos son didácticos: no validan documentos oficiales, no implementan
  autenticación, concurrencia, cobros, interfaz gráfica ni persistencia.
- `ValueError` comunica valores inválidos.
- `unittest` comprueba las reglas del modelo con once pruebas reproducibles.

## Mejoras propuestas

Persistencia en JSON, catálogo de usuarios, reservas futuras, interfaz de usuario
y gestión de errores mediante excepciones específicas.

## Acceso del docente

Este repositorio es privado. El docente necesita acceso como colaborador para
ver el código y descargar el informe. El acceso al repositorio se mantiene privado.

## Referencias técnicas

- Python Software Foundation: https://docs.python.org/3/tutorial/classes.html
- Módulo abc: https://docs.python.org/3/library/abc.html
- Object Management Group, UML 2.5.1: https://www.omg.org/spec/UML/2.5.1
