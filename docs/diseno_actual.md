# Diseño del sistema de estacionamiento

## Problema y responsabilidades

El operador necesita registrar usuarios y vehículos, asignar una plaza compatible,
controlar la permanencia, cobrar y recuperar la información después de cerrar.
El operador utiliza la interfaz; el usuario del estacionamiento es una entidad del
negocio y no inicia sesión ni maneja directamente esta aplicación.

| Concepto | Representación | Responsabilidad |
| --- | --- | --- |
| Persona | Persona, Usuario, Operador | Identidad, nombre y autorización |
| Vehículo | Vehiculo y cuatro subclases | Placa y categoría admitida |
| Plaza | Espacio | Tipo permitido y estado |
| Estacionamiento | Estacionamiento | Coordinar ingresos, reservas y salidas |
| Permanencia | Registro | Relacionar usuario, vehículo, espacio y horas |
| Cobro | Tarifario, Cotizacion, Pago | Calcular el importe y registrar el pago |
| Archivo | Almacenamiento | Convertir, guardar y reconstruir el estado |
| DNI y placa | Atributos | Identificar entidades; no requieren clases propias |

## Casos de uso

Actor principal: operador de turno. El archivo JSON es un recurso interno, no un actor.
La fuente editable del diagrama es `casos_de_uso.puml`.

| Caso | Flujo correcto | Alternativa |
| --- | --- | --- |
| Registrar usuario | Validar datos y guardar usuario | Indicar el campo inválido sin cerrar el formulario |
| Registrar vehículo | Elegir categoría, validar placa y guardar | Rechazar placa duplicada |
| Registrar ingreso | Verificar autorización y plaza, crear registro y ticket | Rechazar plaza incompatible o vehículo ya ingresado |
| Reservar espacio | Verificar elegibilidad y guardar reserva | Rechazar plaza ocupada o reserva duplicada |
| Cobrar salida | Cotizar, validar pago, cerrar ingreso y emitir comprobante | Cancelar conserva el vehículo dentro |
| Consultar comprobante | Mostrar un pago registrado | Sin pagos se muestra una lista vacía |
| Recuperar información | Leer JSON y reconstruir objetos al abrir | Archivo dañado: informar y conservarlo |

Emitir ticket es obligatorio al registrar ingreso (`include`). Guardar un comprobante
en TXT es opcional al consultarlo (`extend`). No hay procesamiento bancario real.

## Clases que participan en la persistencia

Vista parcial centrada en los cambios de esta versión. Los tipos representan el uso
real del código; Python no obliga a escribir todas las anotaciones.
`+` indica público y `-` privado. `$` identifica un miembro de clase en Mermaid.
`desde_diccionario` es un método de clase con `@classmethod`, no un `@staticmethod`.

```mermaid
classDiagram
    class Persona {
        <<abstract>>
        -str __nombre_completo
        -str __documento
        +nombre_completo str
        +documento str
        +describir_rol()* str
    }
    class Usuario {
        -str __codigo_usuario
        -bool __autorizado
        +a_diccionario() dict
        +desde_diccionario(datos: dict)$ Usuario
    }
    class Vehiculo {
        -str __placa
        -str __marca
        -str __modelo
        -str __color
        -str __tipo
        +a_diccionario() dict
        +desde_diccionario(datos: dict)$ Vehiculo
    }
    class Motocicleta {
        +str TIPO$ = motocicleta
    }
    class Mototaxi {
        +str TIPO$ = mototaxi
    }
    class Auto {
        +str TIPO$ = auto
    }
    class Camioneta {
        +str TIPO$ = camioneta
    }
    class Almacenamiento {
        +Path ruta
        +guardar(estacionamiento: Estacionamiento, usuarios: list, vehiculos: list) None
        +cargar() tuple_or_None
        +iniciar() tuple
    }
    class Estacionamiento {
        +exportar() dict
        +restaurar(datos: dict, usuarios: dict, vehiculos: dict)$ Estacionamiento
    }
    Persona <|-- Usuario
    Vehiculo <|-- Motocicleta
    Vehiculo <|-- Mototaxi
    Vehiculo <|-- Auto
    Vehiculo <|-- Camioneta
    Almacenamiento ..> Usuario : reconstruye
    Almacenamiento ..> Vehiculo : reconstruye
    Almacenamiento ..> Estacionamiento : guarda y recupera
```

`cargar` devuelve `(estacionamiento, usuarios, vehiculos)` o `None` si no existe
el archivo. `iniciar` crea veinte plazas solo si no hay datos guardados. Fechas ISO
y montos como texto permiten recuperar horas y valores Decimal. La versión JSON
sigue siendo 1 para admitir archivos de la entrega anterior.

## Errores y comprobación

`ErrorEstacionamiento` deriva de `ValueError`; sus subclases distinguen una plaza
no disponible, un vehículo ya ingresado y un archivo inválido. La interfaz puede
seguir capturando `ValueError`. La carga conserva la causa con `raise ... from`.
Los problemas de permisos o disco siguen siendo `OSError`. `with` cierra el archivo
y `finally` limpia el temporal. El cierre normal de consola también guarda los datos.

Se verificaron 43 pruebas: dominio, validaciones, cobros, formularios, guardado y
recuperación. Los cuatro tipos de vehículo se recuperan con su clase original;
se conserva el cero inicial del DNI, las referencias entre objetos y los pagos.
La carga rechaza identidades duplicadas sin sobrescribir el archivo.
