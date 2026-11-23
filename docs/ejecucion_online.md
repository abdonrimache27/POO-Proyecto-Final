# Ejecución online del sistema

## Consola con GitHub Codespaces

1. Abra el repositorio privado con su cuenta de GitHub.
2. Seleccione **Code → Codespaces → Create codespace on main**.
3. En la terminal del entorno ejecute:

   ```bash
   python src/principal.py
   ```

Esto ejecuta la versión de consola, no la ventana gráfica. Esa entrada mantiene
los datos en memoria; el guardado JSON corresponde a `src/interfaz.py`.
Codespaces utiliza los recursos y las condiciones de uso de su cuenta.

## La ventana Tkinter en el navegador

Tkinter requiere una pantalla gráfica. Para mostrar la misma aplicación desde
Codespaces hay que preparar un contenedor con escritorio remoto, instalar Python
con Tkinter y conectar el navegador mediante noVNC. El proyecto actual no incluye
esa configuración ni un despliegue online probado.

La función oficial `desktop-lite` de Development Containers proporciona un
escritorio virtual. Una vez configurado:

1. Abra el puerto **6080** en la pestaña **Ports**, manteniendo el acceso privado.
2. Abra su dirección en el navegador y conecte con las credenciales configuradas
   para el escritorio.
3. Desde la terminal del entorno gráfico ejecute `python3 src/interfaz.py`.
4. Conserve un respaldo de `datos/estacionamiento.json` antes de eliminar el
   entorno. Los datos se guardarán en ese entorno remoto, no en su computadora.

La instalación debe comprobarse en el contenedor elegido. Ejecutar simplemente
`python src/interfaz.py` en un Codespace sin escritorio no basta para mostrarla.
No cambie el puerto a público para compartir datos de usuarios.

## Aplicación web con un enlace

Para ofrecer una página que el docente pueda abrir directamente, habría que
crear una interfaz web y adaptar la persistencia y el acceso para el servidor.
Las clases del dominio pueden reutilizarse. La versión Tkinter no se convierte
en web por subirla a GitHub o a GitHub Pages.

## Fuentes oficiales

- [Inicio rápido de GitHub Codespaces](https://docs.github.com/en/codespaces/getting-started/quickstart).
- [Escritorio remoto desktop-lite](https://github.com/devcontainers/features/tree/main/src/desktop-lite).
- [Puertos en Codespaces](https://docs.github.com/en/codespaces/developing-in-a-codespace/forwarding-ports-in-your-codespace).
- [Limitación de Tkinter en PythonAnywhere](https://help.pythonanywhere.com/pages/TkinterPygameEtc).
