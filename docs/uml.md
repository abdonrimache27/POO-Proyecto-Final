# UML del sistema de estacionamiento

Versión con Tkinter y persistencia JSON. Corresponde al código publicado el 18 de noviembre de 2026.

## Clases completas

```mermaid
classDiagram
class Almacenamiento {
  +__init__(ruta)
  +guardar(estacionamiento, usuarios, vehiculos)
  +cargar()
}
class Tarifario {
  -__tarifas
  +__init__()
  +tarifas property
  +tarifa(tipo)
  +actualizar(tipo, valor)
}
class Cotizacion {
  -__horas
  -__registro
  -__salida
  -__tarifa
  +__init__(registro, salida, tarifa)
  +registro property
  +salida property
  +tarifa property
  +horas property
  +total property
  +detalle()
}
class Pago {
  -__cotizacion
  -__medio
  -__numero
  -__recibido
  -__referencia
  +__init__(numero, cotizacion, medio, recibido, referencia)
  +numero property
  +cotizacion property
  +medio property
  +total property
  +vuelto property
  +referencia property
  +comprobante()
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
  -__pagos
  -__registros
  -__reservas
  -__tarifario
  -__tarifas_ingreso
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
  +tarifario property
  +pagos property
  +cotizar_salida(codigo, momento)
  +cobrar_salida(cotizacion, medio, recibido, referencia)
  +ticket_ingreso(registro)
  +exportar()
  +restaurar(datos, usuarios, vehiculos)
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
class ErrorCampo {
  +__init__(campo, mensaje)
}
class Formulario {
  +__init__(aplicacion, titulo, campos, guardar, nota)
  +valor(campo, validar)
  +confirmar(guardar)
}
class Aplicacion {
  +__init__(raiz, ruta_datos)
  +actualizar()
  +cerrar()
  +guardar_datos()
  +pulsar(evento)
  +tabla(columnas, filas)
  +refrescar()
  +seleccionado()
  +nuevo_usuario()
  +nuevo_vehiculo()
  +nuevo_movimiento(reserva)
  +espacios_para(usuario, vehiculo, reserva)
  +salida()
  +autorizacion()
  +cancelar_reserva()
  +nueva_incidencia()
  +ver_incidencia()
  +ver_ticket()
  +ver_comprobante()
  +documento(titulo, contenido)
}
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
class Motocicleta {
  +__init__(placa, marca, modelo, color)
}
class Mototaxi {
  +__init__(placa, marca, modelo, color)
}
class Auto {
  +__init__(placa, marca, modelo, color)
}
class Camioneta {
  +__init__(placa, marca, modelo, color)
}
Persona <|-- Usuario
Persona <|-- Operador
Usuario <|-- UsuarioOperador
Operador <|-- UsuarioOperador
Vehiculo <|-- Motocicleta
Vehiculo <|-- Mototaxi
Vehiculo <|-- Auto
Vehiculo <|-- Camioneta
ValueError <|-- ErrorCampo
Aplicacion "1" *-- "1" Estacionamiento
Aplicacion "1" *-- "1" Almacenamiento
Aplicacion "1" --> "0..*" Usuario
Aplicacion "1" --> "0..*" Vehiculo
Aplicacion "1" <-- "0..*" Formulario : aplicacion
Estacionamiento "1" *-- "0..*" Espacio
Estacionamiento "1" *-- "1" Tarifario
Estacionamiento "1" --> "0..*" Registro
Estacionamiento "1" --> "0..*" Reserva
Estacionamiento "1" --> "0..*" Incidencia
Estacionamiento "1" --> "0..*" Pago
Pago "0..*" --> "1" Cotizacion
Cotizacion "0..*" --> "1" Registro
Almacenamiento ..> Estacionamiento : exportar y restaurar
Formulario ..> ErrorCampo : presenta validacion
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

Los atributos con doble guion bajo se muestran privados. Las propiedades permiten acceso controlado. Las vistas PNG resumen miembros; este diagrama contiene los métodos y propiedades extraídos del código. La multiplicidad histórica no autoriza ocupaciones simultáneas. UsuarioOperador está definido, pero el formulario crea Usuario. No existe relación de propiedad Usuario–Vehiculo.

## Componentes

```mermaid
flowchart LR
    interfaz[interfaz.py] --> personas[personas.py]
    interfaz --> vehiculo[vehiculo.py]
    interfaz --> estacionamiento[estacionamiento.py]
    interfaz --> almacenamiento[almacenamiento.py]
    interfaz --> diseno[diseno.py]
    interfaz --> validaciones[validaciones.py]
    estacionamiento --> eventos[eventos.py]
    estacionamiento --> cobros[cobros.py]
    almacenamiento --> estacionamiento
    almacenamiento --> datos[(datos/estacionamiento.json)]
    principal[principal.py consola] --> estacionamiento
```

## Secuencia del guardado

```mermaid
sequenceDiagram
    actor Operador
    participant F as Formulario
    participant A as Aplicacion
    participant E as Estacionamiento
    participant J as Almacenamiento
    participant D as Archivo JSON
    Operador->>F: Confirmar datos
    F->>A: Validar y ejecutar operación
    A->>E: Actualizar objetos
    F->>A: refrescar()
    A->>J: guardar(estado, usuarios, vehículos)
    J->>E: exportar()
    J->>D: Escribir temporal y fsync
    J->>D: os.replace(temporal, destino)
    alt Escritura correcta
        A-->>Operador: Actualizar panel y mostrar documento
    else Error de escritura
        A-->>Operador: Avisar y conservar cambios en memoria
    end
```

Al iniciar, cargar reconstruye las instancias y sus referencias; después se evalúan los vencimientos. El guardado se invoca desde refrescar y al cerrar. Si falla, no se confirma el cierre; no hay reversión de la operación en memoria. La consola no utiliza Almacenamiento.
