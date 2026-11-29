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
Se verificaron 49 pruebas. No hay autenticación, roles individuales ni pagos bancarios reales.

Consulte los [diagramas UML](uml.md) y la [ejecución en red](ejecucion_online.md).
