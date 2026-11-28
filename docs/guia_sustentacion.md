# Guía de sustentación del trabajo final de POO

Sistema de estacionamiento · Material de repaso para el equipo · 28 de noviembre de 2026

El proyecto registra usuarios y vehículos, controla veinte plazas, emite tickets, calcula cobros y conserva los datos en JSON. Esta guía contiene preguntas probables, no preguntas confirmadas del docente. Practiquen la respuesta y localicen el código antes de exponer.

## I Clases y principios de POO

### 1. ¿Dónde está el encapsulamiento?

En atributos como __documento y __nombre_completo de Persona. Se consultan mediante propiedades; el setter de nombre valida antes de cambiar el valor. El doble guion bajo modifica el nombre internamente, pero no cifra el dato ni constituye seguridad absoluta.

Mostrar: src/personas.py → Persona.nombre_completo y documento.

### 2. ¿Dónde está la herencia y para qué sirve super?

Motocicleta, Mototaxi, Auto y Camioneta heredan de Vehiculo. Reutilizan placa, marca, modelo y color; cada subclase fija su tipo. super().__init__ llama al constructor base y evita repetir esa inicialización.

Mostrar: src/vehiculo.py → Vehiculo y sus cuatro subclases.

### 3. ¿Dónde están la abstracción y el polimorfismo?

Persona hereda de ABC y declara describir_rol con @abstractmethod. Usuario y Operador implementan el mismo método con respuestas distintas. No se instancia Persona directamente. Las tarifas se consultan en Tarifario; no son un método sobrescrito en cada vehículo.

Mostrar: src/personas.py → Persona, Usuario y Operador.

### 4. ¿Qué son los decoradores usados?

@property permite consultar un método como atributo; @nombre_completo.setter controla su asignación. @abstractmethod exige una implementación en las clases concretas. @classmethod recibe la clase en cls y permite reconstruir objetos desde un diccionario.

Mostrar: src/personas.py → nombre_completo y Usuario.desde_diccionario.

### 5. ¿Existe herencia múltiple?

Sí: UsuarioOperador hereda de Usuario y Operador. Persona es el antecesor común. El MRO determina la búsqueda de métodos; esta clase usa inicialización explícita y está probada, pero el formulario gráfico crea Usuario.

Mostrar: src/personas.py → UsuarioOperador; consultar UsuarioOperador.__mro__.

## II Relaciones reglas y errores

### 6. ¿Qué diferencia hay entre composición y asociación?

Estacionamiento crea y administra sus Espacio y su Tarifario: composición. Registro referencia un Usuario, un Vehiculo y un Espacio ya existentes: asociación. El registro no debe crear copias independientes de esas entidades.

Mostrar: src/estacionamiento.py → __init__ y agregar_espacio; src/eventos.py → Registro.

### 7. ¿Por qué una motocicleta solo puede elegir plazas de moto?

Aplicacion.espacios_para filtra por tipo, disponibilidad, autorización y reservas. Además, el dominio vuelve a validar al registrar el ingreso; no depende únicamente de lo mostrado en el desplegable.

Mostrar: src/interfaz.py → espacios_para; src/estacionamiento.py → registrar_ingreso.

### 8. ¿Qué pasa si escribo letras o doce dígitos en el DNI?

La validación rechaza el dato con un mensaje específico. Formulario conserva los otros campos y permite corregirlo. El DNI se conserva como texto, por lo que no pierde un cero inicial.

Mostrar: src/validaciones.py → dni; src/interfaz.py → Formulario.valor y confirmar.

### 9. ¿Cómo aplicaron las excepciones?

Las reglas lanzan errores y la interfaz los captura para informar sin cerrar el formulario. ErrorEstacionamiento deriva de ValueError; EspacioNoDisponible, VehiculoYaIngresado y ArchivoDatosInvalido diferencian fallos concretos. Los errores de disco se capturan como OSError.

Mostrar: src/errores.py; src/interfaz.py → guardar_datos.

### 10. ¿Para qué sirven with finally y raise from?

with cierra el archivo al salir del bloque. finally limpia el archivo temporal, incluso si falla la escritura. raise ArchivoDatosInvalido(...) from error conserva la causa original para poder diagnosticar el problema.

Mostrar: src/almacenamiento.py → guardar y cargar.

### 11. ¿Cómo se calcula el cobro?

Se cobra por hora iniciada, con una hora mínima. Un auto cuesta S/ 5 por hora: 60 minutos cuestan S/ 5 y 60 minutos con un segundo cuestan S/ 10. Se usa Decimal para los montos. La tarifa se conserva desde el ingreso y la salida se fija al abrir la cotización.

Mostrar: src/cobros.py → Cotizacion; src/estacionamiento.py → cotizar_salida.

## III Persistencia UML y alcance

### 12. ¿Cómo se guardan y recuperan los objetos?

Usuario y Vehiculo producen diccionarios con a_diccionario. Almacenamiento guarda JSON y, al abrir, usa desde_diccionario y Estacionamiento.restaurar para reconstruir las instancias y sus referencias. No se guardan objetos Python directamente dentro de JSON.

Mostrar: src/almacenamiento.py → guardar, cargar e iniciar.

### 13. ¿Dónde está el JSON y qué pasa si no existe o está dañado?

Está en datos/estacionamiento.json, junto a src. Si no existe, se crean las veinte plazas iniciales. Si está dañado, se informa el error y se conserva el archivo. La escritura utiliza un temporal y os.replace; no genera un historial de respaldos.

Mostrar: src/almacenamiento.py; abrir el archivo JSON con el programa cerrado.

### 14. ¿Cómo se conservan las relaciones y los tipos?

La carga crea usuarios y vehículos, y los relaciona por código, placa y número de espacio. Vehiculo.desde_diccionario elige la subclase según tipo. Fechas y montos se guardan como texto y se reconstruyen como datetime y Decimal.

Mostrar: src/vehiculo.py → desde_diccionario; src/estacionamiento.py → exportar y restaurar.

### 15. ¿Quién es el actor y qué significan include y extend?

El actor principal es el operador que utiliza la aplicación. Emitir ticket forma parte obligatoria de registrar ingreso: include. Guardar el comprobante en TXT es una acción opcional al consultarlo: extend. El archivo JSON es un recurso interno, no un actor.

Mostrar: docs/casos_de_uso.puml y docs/diseno_actual.md.

### 16. ¿Cómo se lee el diagrama de clases?

La caja separa nombre, atributos y operaciones. + indica público y − privado; los tipos describen el uso de cada dato. La abstracción se señala con cursiva o estereotipo y los miembros de clase se distinguen de los de instancia. TIPO pertenece a cada subclase de vehículo.

Mostrar: docs/diseno_actual.md → vista parcial de clases de persistencia.

### 17. ¿Qué está comprobado y qué no hace el sistema?

Pasaron 43 pruebas de dominio, validaciones, cobros, formularios y persistencia. No realiza transferencias reales, no emite comprobantes tributarios, no autentica operadores ni coordina varias instancias sobre el mismo JSON. Ambas entradas guardan datos, pero deben usarse de una en una.

Mostrar: tests/ y README.md.

## IV Demostración breve para el docente

Duración sugerida: 5 a 7 minutos. Usen una copia del proyecto con datos ficticios, sin modificar los registros personales de otra sesión.

Desde la raíz del proyecto ejecutar python src/interfaz.py. Mostrar las veinte plazas, cinco por tipo.

Registrar un usuario de prueba. Escribir letras en DNI, luego doce dígitos; mostrar el mensaje y corregir a 01234567. Explicar por qué se conserva el cero inicial.

Usar una placa ficticia como MOT123. Registrar ingreso y mostrar que el selector ofrece únicamente plazas compatibles. Abrir el ticket y señalar la hora y tarifa.

Iniciar la salida. En efectivo, intentar un importe menor al total, corregirlo y confirmar. Mostrar el vuelto, comprobante y plaza liberada. Cancelar el cobro, en cambio, no libera la plaza.

Cerrar normalmente la aplicación, revisar datos/estacionamiento.json y abrir otra vez. Mostrar que el usuario, vehículo, ingreso y comprobante continúan registrados.

En PowerShell ejecutar $env:PYTHONPATH="src" y después python -m unittest discover -s tests -v. Explicar un caso, por ejemplo la recuperación de un pago o la conservación del archivo ante un fallo de escritura.

## Preparación del equipo

Distribuyan la explicación en tres partes: clases y relaciones; interfaz, validaciones y cobros; JSON, excepciones y pruebas. Todos deben poder ejecutar el flujo completo y localizar los métodos citados. No memoricen solo definiciones: expliquen qué dato entra, qué regla se verifica y qué objeto cambia.

Si preguntan por una función que no está implementada, descríbanla como mejora futura. Esta guía corresponde al código revisado el 28 de noviembre de 2026; el informe principal anterior no incluye todos estos últimos cambios.
