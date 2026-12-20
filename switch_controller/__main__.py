"""Punto de entrada para Bluetooth y dry-run."""

import argparse
import asyncio
import logging
import re
import signal
import sys
from pathlib import Path

from .config import load_config
from .movement import run_movements

log = logging.getLogger(__name__)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Emula un mando Nintendo Switch Pro por Bluetooth.",
        allow_abbrev=False,
    )
    parser.add_argument("--dry-run", action="store_true", help="Simula el joystick.")
    parser.add_argument("--config", type=Path, default=Path("config.json"))
    parser.add_argument("--reconnect-bt-addr", metavar="MAC", help="MAC de la Switch.")
    args = parser.parse_args()
    if args.reconnect_bt_addr is not None:
        if args.dry_run:
            parser.error("--reconnect-bt-addr requiere el modo Bluetooth.")
        if not re.fullmatch(r"(?:[0-9a-fA-F]{2}:){5}[0-9a-fA-F]{2}", args.reconnect_bt_addr):
            parser.error("La MAC debe tener el formato AA:BB:CC:DD:EE:FF.")
        args.reconnect_bt_addr = args.reconnect_bt_addr.upper()
    return args


async def simulate_stick(x: float, y: float) -> None:
    log.info("Simulación del joystick: (%+.3f, %+.3f).", x, y)


async def run(args: argparse.Namespace) -> None:
    config = load_config(args.config)
    if args.dry_run:
        log.info("Modo de simulación. Pulsa Ctrl+C para terminar.")
        try:
            await run_movements(config, simulate_stick)
        finally:
            await simulate_stick(0, 0)
            log.info("Joystick simulado en neutro. Simulación cerrada.")
        return

    if sys.platform != "linux":
        raise RuntimeError("Bluetooth requiere Linux. Usa --dry-run en Windows.")

    # La simulación y --help nunca importan las dependencias de Linux.
    from .bluetooth import BluetoothController

    controller = BluetoothController(args.reconnect_bt_addr)
    try:
        await controller.connect()
        await run_movements(config, controller.send_stick)
    finally:
        await controller.close()


async def run_with_sigint(args: argparse.Namespace) -> int:
    loop = asyncio.get_running_loop()
    task = asyncio.current_task()
    stopping = False

    def interrupt(_signum, _frame):
        nonlocal stopping
        # Un segundo Ctrl+C no interrumpe el envío a neutro ni el cierre.
        if not stopping:
            stopping = True
            loop.call_soon_threadsafe(task.cancel)

    previous_handler = signal.signal(signal.SIGINT, interrupt)
    try:
        await run(args)
    except asyncio.CancelledError:
        if not stopping:
            raise
        log.info("Ejecución interrumpida con Ctrl+C.")
        return 130
    finally:
        signal.signal(signal.SIGINT, previous_handler)
    return 0


def main() -> int:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    args = parse_args()
    try:
        return asyncio.run(run_with_sigint(args))
    except KeyboardInterrupt:
        return 130
    except (ValueError, RuntimeError) as error:
        log.error("%s", error)
        return 1
    except Exception:
        log.exception("La ejecución terminó por un error.")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
