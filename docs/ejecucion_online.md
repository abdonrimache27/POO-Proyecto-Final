# Ejecución compartida en red

1. Extraiga el proyecto y abra una terminal en la raíz.
2. Ejecute `python src/servidor.py --host 0.0.0.0 --port 8000 --datos datos/pruebas_clase.json`.
3. En el servidor abra `http://localhost:8000`.
4. Consulte la IPv4 del adaptador activo con `ipconfig`.
5. Los compañeros abren `http://IP-DEL-SERVIDOR:8000` desde la misma red.
6. Mantenga la terminal y el equipo encendidos. Ctrl+C detiene el servidor.

localhost designa el dispositivo de quien abre el navegador; no se comparte esa dirección.
0.0.0.0 permite escuchar conexiones, pero tampoco es la dirección para los compañeros.
Si no conecta, verifique el acceso local, la IP, el puerto y la red. Si Windows pide permiso,
permita Python solo en la red privada de confianza. No desactive el firewall completo.
La red del aula puede aislar dispositivos: esa conectividad debe comprobarse en clase.

El archivo indicado por --datos se resuelve desde la terminal. Sin esa opción se usa
`datos/estacionamiento.json` junto a src. Abra una sola entrada por JSON y haga respaldos
con el servidor detenido. No publique datos personales en GitHub.

GitHub almacena el código; no ejecuta automáticamente Python. Tkinter es de escritorio;
servidor.py ofrece la nueva interfaz web. Todos deben usar la misma instancia para compartir datos.
GitHub Pages no ejecuta este servidor Python.

Codespaces puede ejecutar Python y reenviar puertos, privados por defecto. No se configuró
un despliegue remoto. Antes de exponer esta aplicación en internet deben añadirse autenticación,
configuración del proxy HTTPS y pruebas; la comprobación de origen actual espera HTTP directo.
[Puertos en Codespaces](https://docs.github.com/en/codespaces/developing-in-a-codespace/forwarding-ports-in-your-codespace).

La biblioteca http.server está destinada aquí a una práctica académica, no a producción.
[Documentación de Python](https://docs.python.org/3/library/http.server.html).
