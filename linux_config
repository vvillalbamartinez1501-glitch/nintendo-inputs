Abre la **Terminal** en Linux Mint (atajo: `Ctrl + Alt + T`) y ejecuta los pasos en orden. Te pedirán tu contraseña de usuario al usar `sudo` (al escribirla en Linux no se ven asteriscos ni letras; es normal, escríbela y pulsa `Enter`).

1. **Actualizar el sistema e instalar Git, Python y las dependencias base**
Aunque `setup.sh` ya instala los paquetes de Python y Bluetooth, necesitas `git` para descargar el repositorio y es buena idea dejar todo listo desde el primer comando:
```bash
sudo apt update && sudo apt install -y git python3 python3-venv python3-dbus bluez libhidapi-hidraw0

```


*Verificación:* al terminar no debe aparecer ningún mensaje de error (`E: ...`). Comprueba que tienes Python 3.10 o superior ejecutando:
```bash
python3 --version

```


2. **Activar y comprobar el servicio de Bluetooth**
```bash
sudo systemctl enable --now bluetooth

```


*Verificación:* ejecuta `bluetoothctl list` y comprueba que aparece una línea con la palabra `Controller` y una dirección MAC (si no aparece nada, el adaptador Bluetooth no está detectado o está apagado/bloqueado).
3. **Descargar el proyecto desde GitHub**
Sustituye `TU_USUARIO` por tu nombre de usuario real de GitHub:
```bash
cd ~
git clone https://github.com/TU_USUARIO/nintendo-inputs.git
cd nintendo-inputs

```


*(Si tu repositorio es privado, Git te pedirá tu usuario y un Personal Access Token en lugar de tu contraseña normal).*
*Verificación:* ejecuta `ls` y deberías ver archivos como `config.json`, `setup.sh`, `run.sh` y la carpeta `switch_controller`.
4. **Dar permisos de ejecución y preparar el entorno**
```bash
chmod +x setup.sh run.sh
./setup.sh

```


*Verificación:* al finalizar debe mostrarse exactamente el mensaje: `Instalación completa. Ejecuta ./run.sh para emparejar.`
5. **Hacer una prueba rápida en simulación (sin Switch todavía)**
```bash
./run.sh --dry-run

```


*Verificación:* en unos segundos verás el mensaje `Espera hasta el próximo movimiento: ... s.`. Pulsa `Ctrl + C` para confirmar que aparece `Joystick simulado en neutro. Simulación cerrada.`
6. **Emparejar y ejecutar con la Nintendo Switch**
```bash
./run.sh

```


Cuando la terminal muestre `Emparejamiento: abre «Cambiar el orden o el modo de sujeción»`, ve en tu Nintendo Switch a **Mandos → Cambiar el orden o el modo de sujeción**.
*Verificación:* en la Switch aparecerá el mando conectado y en la terminal verás `Mando listo en neutro. MAC para reconectar: XX:XX:XX:XX:XX:XX.` (guarda esa MAC para usarla en próximas sesiones con `./run.sh --reconnect-bt-addr XX:XX:XX:XX:XX:XX`).
