# Sistema de Gestión de Estacionamiento (POO)

Aplicación de consola desarrollada en Python 3.10+ bajo el paradigma de Programación Orientada a Objetos para administrar plazas, usuarios, vehículos, reservas, ingresos, salidas e incidencias de un estacionamiento. No requiere instalar paquetes externos.

---

## Ejecución y Pruebas

### Ejecutar la aplicación
Desde la carpeta raíz del proyecto:

* **Linux / macOS / WSL:**
  ```bash
  python3 src/principal.py
  ```
* **Windows:**
  ```bash
  py src/principal.py
  ```

### Ejecutar las pruebas unitarias
Para verificar las 20 pruebas automatizadas con `unittest`:

* **Linux / macOS / WSL:**
  ```bash
  PYTHONPATH=src python3 -m unittest discover -s tests -v
  ```
* **Windows (PowerShell):**
  ```powershell
  $env:PYTHONPATH="src"; py -m unittest discover -s tests -v
  ```

---

## Flujo de Uso y Reglas del Sistema

* **Configuración inicial:** El sistema inicia con dos plazas para autos y una para moto.
* **Operación básica:** Primero registre un usuario y un vehículo. Luego consulte disponibilidad de espacios y registre un ingreso o una reserva inmediata usando sus códigos. Para registrar la salida, utilice el número de registro generado al ingresar.
* **Persistencia y tiempo:** Los datos se conservan en memoria durante la sesión y se reinician al cerrar el programa. La permanencia se calcula en minutos completos y no se realizan cobros.

---

## Validaciones de Entrada

* **DNI:** Debe contener exactamente 8 dígitos (`0-9`), sin letras ni espacios. Se conserva como texto para admitir ceros iniciales y no se admiten usuarios con el mismo DNI durante la sesión (valida formato, no consulta identidad en RENIEC).
* **Nombres y Códigos:** Los nombres admiten letras, espacios, apóstrofos y guiones. Los códigos se normalizan a mayúsculas y admiten letras, números y guiones entre grupos.
* **Placas:** Admiten 6 caracteres alfanuméricos, con guion central opcional; se normalizan para detectar duplicados (regla del proyecto para vehículos admitidos).
* **Datos obligatorios y rangos:** Marca, modelo, color, tipo y descripción de incidencia deben estar completos. El menú admite reservas de `1` a `1440` minutos, y los números de registro y reserva deben ser enteros positivos. Las entradas inválidas muestran un mensaje y permiten continuar con el menú.

---

## Documentación

* [Modelo UML](docs/uml.md)
* [Requisitos](docs/requisitos.md)
* [Informe del trabajo final](docs/reports/Trabajo_Final_POO_Estacionamiento.docx)
* [Ejemplo de ejecución en consola](docs/reports/demo_output.txt)

### Diagramas UML
* **Roles:** `docs/diagrams/uml_roles.png`
* **Espacios:** `docs/diagrams/uml_spaces.png`
* **Eventos:** `docs/diagrams/uml_events.png`

---

## Estructura de Archivos

```text
POO-Proyecto-Final/
├── src/                        # Código fuente
│   ├── estacionamiento.py      # Plazas y operaciones
│   ├── eventos.py              # Registros, reservas e incidencias
│   ├── personas.py             # Personas y roles
│   ├── principal.py            # Menú del sistema
│   ├── validaciones.py         # Validaciones de entrada
│   └── vehiculo.py             # Datos del vehículo
├── tests/                      # Pruebas automatizadas
│   ├── test_sistema.py         # Pruebas del sistema
│   └── test_validaciones.py    # Pruebas de validaciones
├── docs/                       # Documentación e informes
│   ├── diagrams/               # Diagramas UML en PNG
│   ├── reports/                # Informe Word y salida demo
│   ├── requisitos.md           # Requisitos del proyecto
│   └── uml.md                  # Modelado UML
└── README.md
```
