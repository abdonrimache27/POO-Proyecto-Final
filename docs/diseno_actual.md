# Diseño del sistema

Consola, Tkinter y web reutilizan las clases del dominio. Estacionamiento controla
compatibilidad, ocupación, reservas y cobros; Almacenamiento guarda y reconstruye JSON.
Los identificadores mantienen referencias a los mismos objetos; datetime y Decimal
se reconstruyen a partir de cadenas. El temporal y os.replace reducen el riesgo de
truncar el archivo, pero no crean respaldos ni coordinan procesos diferentes.

SistemaCompartido mantiene un estado para todos los navegadores. RLock protege la
validación, modificación y escritura. Se copia el grafo antes de operar y se restaura
si falla la operación o el guardado, invalidando las cotizaciones pendientes.
Solo después de guardar se informa éxito. Abra un único proceso por JSON.

La web consulta cambios cada tres segundos y filtra espacios compatibles. El servidor
vuelve a validar; no confía en el desplegable. Las cotizaciones duran sesenta segundos.
Se verificaron 55 pruebas. No hay autenticación, roles individuales ni pagos bancarios reales.

Consulte los [diagramas UML](uml.md) y la [ejecución en red](ejecucion_online.md).

## Registro conjunto

Tkinter y web comparten registro.registrar: primero validan nombre, DNI, tipo y placa,
comprueban duplicados y después agregan ambos objetos. El código REG-0001, REG-0002,
etc. continúa después del mayor registro guardado. Un intento rechazado no consume código.
Vehiculo conserva una referencia privada al Usuario y expone propietario como propiedad
sin setter. JSON guarda su código; la carga reconstruye la referencia al mismo objeto.
Los archivos previos sin propietario requieren vinculación explícita desde la interfaz.

La selección de usuario limita las placas a las que le pertenecen. También filtra plazas
por tipo, disponibilidad y reservas. El dominio impide que un usuario tenga dos ingresos
abiertos, además de comprobar la placa y el espacio. La salida muestra propietario y placa.

El registro conjunto solicita nombre completo, DNI, placa, tipo y marca. Modelo y color no se solicitan; sus datos anteriores se conservan. En registros nuevos se guardan como No especificado para mantener compatible el formato JSON.
