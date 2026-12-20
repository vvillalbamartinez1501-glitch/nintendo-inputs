"""Carga y valida la configuración de los movimientos."""

import json
import math
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Config:
    interval_min_s: float
    interval_max_s: float
    movement_ms: float
    intensity_pct: float
    pause_ms: float


def _number(data: dict, key: str) -> float:
    if key not in data:
        raise ValueError(f"Falta el parámetro '{key}'.")
    value = data[key]
    if type(value) in (int, float):
        try:
            if math.isfinite(value):
                return float(value)
        except OverflowError:
            pass
    raise ValueError(f"'{key}' debe ser un número finito.")


def load_config(path: Path) -> Config:
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as error:
        raise ValueError(
            f"{path}: JSON inválido en la línea {error.lineno}, "
            f"columna {error.colno}."
        ) from error
    except (OSError, UnicodeError) as error:
        raise ValueError(f"No se pudo leer '{path}' como UTF-8: {error}") from error

    if not isinstance(data, dict):
        raise ValueError("La configuración debe ser un objeto JSON.")

    config = Config(
        interval_min_s=_number(data, "interval_min_s"),
        interval_max_s=_number(data, "interval_max_s"),
        movement_ms=_number(data, "movement_ms"),
        intensity_pct=_number(data, "intensity_pct"),
        pause_ms=_number(data, "pause_ms"),
    )
    if not 0 <= config.interval_min_s <= config.interval_max_s:
        raise ValueError("Los intervalos deben cumplir 0 <= mínimo <= máximo.")
    if config.movement_ms <= 0:
        raise ValueError("'movement_ms' debe ser mayor que 0.")
    if not 0 <= config.intensity_pct <= 100:
        raise ValueError("'intensity_pct' debe estar entre 0 y 100.")
    if config.pause_ms < 0:
        raise ValueError("'pause_ms' debe ser mayor o igual que 0.")
    return config
