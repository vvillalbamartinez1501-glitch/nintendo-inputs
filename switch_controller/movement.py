"""Secuencia común al mando Bluetooth y a la simulación."""

import asyncio
import logging
import random
from collections.abc import Awaitable, Callable

from .config import Config

log = logging.getLogger(__name__)
SendStick = Callable[[float, float], Awaitable[None]]


async def run_movements(config: Config, send_stick: SendStick) -> None:
    intensity = config.intensity_pct / 100
    pulse_s = config.movement_ms / 1000
    pause_s = config.pause_ms / 1000

    while True:
        delay = random.uniform(config.interval_min_s, config.interval_max_s)
        log.info("Espera hasta el próximo movimiento: %.3f s.", delay)
        await asyncio.sleep(delay)

        # Cada eje y cada sentido inicial tienen la misma probabilidad.
        axis = random.choice(("horizontal", "vertical"))
        sign = random.choice((-1, 1))
        if axis == "horizontal":
            x, y = sign * intensity, 0
            directions = ("izquierda", "derecha")
        else:
            x, y = 0, sign * intensity
            directions = ("atrás", "adelante")
        first, opposite = directions if sign == -1 else directions[::-1]

        for direction, stick_x, stick_y, neutral_ms, neutral_s in (
            (first, x, y, config.pause_ms, pause_s),
            (opposite, -x, -y, 0, 0),
        ):
            await send_stick(stick_x, stick_y)
            log.info(
                "%s: %s durante %g ms al %g %%.",
                axis, direction, config.movement_ms, config.intensity_pct,
            )
            await asyncio.sleep(pulse_s)
            await send_stick(0, 0)
            log.info("Joystick en neutro (0, 0). Pausa: %g ms.", neutral_ms)
            if neutral_s:
                await asyncio.sleep(neutral_s)

        log.info("Ciclo completado con el joystick en neutro.")
