# Modelo UML del sistema de estacionamiento

Los nombres corresponden al código en español. Los atributos con doble guion bajo se representan con visibilidad privada (−); las propiedades públicas controlan su consulta o modificación.

```mermaid
classDiagram
class Persona {
  <<abstract>>
  -__documento
  -__nombre_completo
  +__init__(nombre_completo, documento)
  +nombre_completo property
  +describir_rol()
  +mostrar_informacion()
  +documento property
}
class Usuario {
  -__autorizado
  -__codigo_usuario
  +__init__(nombre_completo, documento, codigo_usuario, autorizado)
  +autorizado property
  +describir_rol()
  +mostrar_informacion()
  +codigo_usuario property
}
class Operador {
  -__codigo_empleado
  +__init__(nombre_completo, documento, codigo_empleado)
  +describir_rol()
  +mostrar_informacion()
  +codigo_empleado property
}
class UsuarioOperador {
  -__codigo_empleado
  +__init__(nombre_completo, documento, codigo_usuario, codigo_empleado, autorizado)
  +describir_rol()
  +codigo_empleado property
  +mostrar_informacion()
}
class Vehiculo {
  -__color
  -__marca
  -__modelo
  -__placa
  -__tipo
  +__init__(placa, marca, modelo, color, tipo)
  +placa property
  +tipo property
  +color property
  +marca property
  +modelo property
}
class Registro {
  -__codigo
  -__entrada
  -__espacio
  -__salida
  -__usuario
  -__vehiculo
  +__init__(codigo, usuario, vehiculo, espacio, entrada)
  +salida property
  +cerrar(momento)
  +minutos_permanencia()
  +codigo property
  +entrada property
  +espacio property
  +usuario property
  +vehiculo property
}
class Reserva {
  -__codigo
  -__espacio
  -__estado
  -__fin
  -__inicio
  -__usuario
  -__vehiculo
  +__init__(codigo, usuario, vehiculo, espacio, inicio, fin)
  +estado property
  +es_valida(momento)
  +finalizar(estado)
  +codigo property
  +espacio property
  +fin property
  +inicio property
  +usuario property
  +vehiculo property
}
class Incidencia {
  -__codigo
  -__descripcion
  -__espacio
  -__momento
  -__tipo
  -__usuario
  -__vehiculo
  +__init__(codigo, momento, tipo, descripcion, usuario, vehiculo, espacio)
  +detalle()
  +codigo property
  +descripcion property
  +espacio property
  +momento property
  +tipo property
  +usuario property
  +vehiculo property
}
class Espacio {
  -__estado
  -__numero
  -__tipo_permitido
  -__zona
  +__init__(numero, zona, tipo_permitido)
  +estado property
  +esta_disponible()
  +admite(vehiculo)
  #_cambiar_estado(estado)
  +numero property
  +tipo_permitido property
  +zona property
}
class Estacionamiento {
  -__espacios
  -__incidencias
  -__nombre
  -__registros
  -__reservas
  +__init__(nombre)
  +agregar_espacio(numero, zona, tipo_permitido)
  #_buscar_espacio(numero)
  #_validar_acceso(usuario, vehiculo, espacio)
  +actualizar(momento)
  +contar_disponibles(momento)
  +reservar(usuario, vehiculo, numero, inicio, fin)
  +cancelar_reserva(codigo)
  +registrar_ingreso(usuario, vehiculo, numero, momento)
  +registrar_salida(codigo, momento)
  +registrar_incidencia(momento, tipo, descripcion, usuario, vehiculo, numero)
  +nombre property
  +espacios property
  +registros property
  +reservas property
  +incidencias property
}
Persona <|-- Usuario
Persona <|-- Operador
Usuario <|-- UsuarioOperador
Operador <|-- UsuarioOperador
Estacionamiento "1" *-- "0..*" Espacio : crea
Estacionamiento "1" --> "0..*" Registro
Estacionamiento "1" --> "0..*" Reserva
Estacionamiento "1" --> "0..*" Incidencia
Registro "0..*" --> "1" Usuario
Registro "0..*" --> "1" Vehiculo
Registro "0..*" --> "1" Espacio
Reserva "0..*" --> "1" Usuario
Reserva "0..*" --> "1" Vehiculo
Reserva "0..*" --> "1" Espacio
Incidencia "0..*" --> "0..1" Usuario
Incidencia "0..*" --> "0..1" Vehiculo
Incidencia "0..*" --> "0..1" Espacio
```

`principal.py` coordina el menú y usa los objetos; no define una clase adicional.
Las colecciones públicas del estacionamiento se consultan como tuplas. Las relaciones históricas no permiten ocupaciones simultáneas de una plaza.
UsuarioOperador representa el rol doble; el menú actual utiliza Usuario y Operador por separado.

## Dependencias de validación

```mermaid
flowchart LR
    principal.py --> personas.py
    principal.py --> vehiculo.py
    principal.py --> estacionamiento.py
    principal.py --> validaciones.py
    personas.py --> validaciones.py
    vehiculo.py --> validaciones.py
    eventos.py --> validaciones.py
    estacionamiento.py --> eventos.py
    test_validaciones.py --> principal.py
    test_validaciones.py --> validaciones.py
```

`validaciones.py` contiene funciones, no una clase adicional. Valida DNI,
nombres, códigos, placas, textos y números enteros positivos. El DNI se
conserva como texto y admite ceros iniciales. El menú controla DNI duplicados
y reservas de 1 a 1440 minutos. `UsuarioOperador` hereda la propiedad
`autorizado` de `Usuario` y presenta la información de sus dos roles.
