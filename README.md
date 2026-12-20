# Nintendo Switch Pro Controller por Bluetooth

Emula un mando Pro desde Linux Mint con Python 3.10+, BlueZ y un adaptador
Bluetooth integrado compatible con Bluetooth clásico (BR/EDR). Tras cada
espera, mueve el joystick izquierdo en un sentido, hace una pausa en neutro,
repite el pulso en el sentido opuesto y vuelve a neutro. El juego determina
cuánto se aproxima el personaje al punto inicial.

## 1. Simular en Windows

1. Instala Python 3.10 o posterior y abre PowerShell en la carpeta del proyecto.
2. Ejecuta:

   ```powershell
   py -m switch_controller --dry-run
   ```

   Si el lanzador `py` no encuentra tu instalación, usa
   `python -m switch_controller --dry-run`. Basta la biblioteca estándar.
3. Pulsa **Ctrl+C** para ver el paso a neutro y el cierre. Para probar varios
   ciclos rápido, copia la configuración y cambia los intervalos a 1 y 2 segundos.

   ```powershell
   Copy-Item config.json config-prueba.json
   # Edita config-prueba.json antes de ejecutar el comando siguiente.
   py -m switch_controller --dry-run --config config-prueba.json
   ```

## 2. Instalar en Linux Mint

Instala Git si hace falta (`sudo apt install git`) y clona el repositorio.
Sustituye `TU_USUARIO` por el propietario del repositorio en GitHub.

```bash
git clone https://github.com/TU_USUARIO/nintendo-inputs.git
cd nintendo-inputs
chmod +x setup.sh run.sh
./setup.sh
```

Ejecuta el instalador como tu usuario habitual. Pedirá `sudo` para APT y creará
`.venv` con acceso a `python3-dbus` del sistema. El lanzador solicitará `sudo`
para el modo Bluetooth. En Linux también puedes simular con `./run.sh --dry-run`.

## 3. Emparejar por primera vez

1. Enciende el Bluetooth de Linux Mint y ejecuta `./run.sh`.
2. Cuando el programa indique que está esperando, abre **Mandos → Cambiar el
   orden o el modo de sujeción** en la Switch. Espera a que aparezca el mando.
3. El mensaje **Mando listo en neutro** confirma que la Switch activó el mando.
   Guarda la MAC que muestra el log si quieres usarla para futuras reconexiones.
4. Sal del menú con un mando físico y abre tu juego o la prueba de joysticks
   de la consola. El primer movimiento llegará tras la espera configurada.
   Pulsa **Ctrl+C** para centrar el joystick y cerrar la conexión. Si el enlace
   se perdió, el programa puede centrar el estado local, pero no enviarlo.

## 4. Reconectar

Con la Switch despierta y el mismo adaptador de Linux Mint, pasa la MAC del
emparejamiento anterior. Sustituye la dirección de ejemplo por la de tu consola.

```bash
./run.sh --reconnect-bt-addr AA:BB:CC:DD:EE:FF
```

Si necesitas recuperar la MAC, revisa el log de emparejamiento o ejecuta
`bluetoothctl devices`. Si falla la reconexión, repite el paso 3 sin la opción
`--reconnect-bt-addr`.

## 5. Configurar el movimiento

Edita `config.json` o usa `--config ruta/al/archivo.json` para elegir otro.

| Clave | Unidad | Regla | Valor inicial |
|---|---|---|---|
| `interval_min_s` | segundos | 0 o más | 120 |
| `interval_max_s` | segundos | Igual o superior al mínimo | 240 |
| `movement_ms` | milisegundos | Mayor que 0, por cada pulso | 180 |
| `intensity_pct` | porcentaje | De 0 a 100 | 35 |
| `pause_ms` | milisegundos | 0 o más, entre los dos pulsos | 250 |

Se eligen al azar la espera, el eje y el primer sentido de cada ciclo. Una
intensidad de 0 mantiene el joystick centrado durante toda la secuencia.

## Problemas de Bluetooth y BlueZ

- **Adaptador ausente o bloqueado.** Comprueba `bluetoothctl list`,
  `bluetoothctl show` y `rfkill list bluetooth`. Activa el adaptador desde
  Linux Mint y verifica que admite BR/EDR.
- **BlueZ inactivo.** Comprueba `systemctl status bluetooth` y arráncalo con
  `sudo systemctl start bluetooth`. Consulta `journalctl -b -u bluetooth`
  para ver los errores del servicio.
- **Puertos HID ocupados o reinicio durante el emparejamiento.** Cierra otras
  instancias del programa. Si el complemento `input` de BlueZ ocupa los
  puertos, joycontrol intenta reiniciar el servicio Bluetooth y puede
  desconectar otros periféricos. Espera a que el programa vuelva a anunciar
  el mando y abre de nuevo el menú de emparejamiento.
  [Incidencia de joycontrol sobre BlueZ](https://github.com/mart1nro/joycontrol/issues/8)
- **La Switch encuentra el mando pero no se activa.** Sal del menú, detén el
  programa y repite el primer emparejamiento. Si llegaste a activar el mando
  antes, prueba la reconexión con su MAC. Algunos adaptadores presentan
  desconexiones. [Problemas documentados por joycontrol](https://github.com/mart1nro/joycontrol#issues)
- **Falta `dbus`, `hid` o `pkg_resources`.** Vuelve a ejecutar
  `./setup.sh` y usa `./run.sh` para que se seleccione el entorno del proyecto.
  Setuptools se fija en una versión que todavía incluye `pkg_resources`.
  [Historial de Setuptools](https://setuptools.pypa.io/en/stable/history.html#v82-0-0)

El primer emparejamiento configura temporalmente la visibilidad y el alias del
adaptador. Joycontrol también ajusta su clase Bluetooth para anunciar un mando.
