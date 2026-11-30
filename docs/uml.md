# Diagramas UML del estacionamiento

Vistas de miembros principales del código actual, con tipos inferidos de su uso.
Cada caja tiene tres compartimentos. + indica público, - privado y # protegido por
convención. La cursiva indica abstracción; el subrayado, miembro de clase. Los métodos
de clase también llevan {classmethod}; las propiedades, {property}.

Las cajas repetidas de Usuario, Vehiculo y Espacio representan las mismas clases;
se repiten para evitar cruces y sus miembros se omiten en esa vista. Las flechas
triangulares indican herencia, el rombo composición y la línea discontinua dependencia.

## Personas y roles

![Personas y roles](diagrams/uml_roles.png)

## Vehículos

Vehiculo referencia a su propietario Usuario. La multiplicidad 0..1 permite abrir
archivos anteriores; cada nuevo registro conjunto exige un propietario.

![Vehículos](diagrams/uml_vehiculos.png)

## Espacios

![Espacios](diagrams/uml_spaces.png)

## Registros reservas e incidencias

![Registros reservas e incidencias](diagrams/uml_events.png)

## Cobros

![Cobros](diagrams/uml_cobros.png)

## Interfaces

![Interfaces](diagrams/uml_interfaz.png)

## Persistencia

![Persistencia](diagrams/uml_persistencia_actual.png)

## Casos de uso

![Casos de uso](diagrams/uml_casos_uso.png)

El actor es el operador. include es obligatorio y extend opcional. Guardar TXT corresponde a Tkinter. Las versiones SVG están en diagrams y pueden ampliarse sin pérdida.
