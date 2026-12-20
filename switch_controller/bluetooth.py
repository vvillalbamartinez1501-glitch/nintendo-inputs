"""Adaptador Linux para la API de joycontrol 0.15."""

import asyncio
import logging
import os

from joycontrol.controller import Controller
from joycontrol.device import HidDevice
from joycontrol.memory import FlashMemory
from joycontrol.protocol import controller_protocol_factory
from joycontrol.server import create_hid_server

log = logging.getLogger(__name__)
SEND_TIMEOUT_S = 2


def _axis_value(amount: float, center: int, below: int, above: int) -> int:
    # Cada lado se escala respecto a su propio extremo calibrado.
    return center + round(amount * (below if amount < 0 else above))


class BluetoothController:
    def __init__(self, reconnect_bt_addr: str | None):
        self._reconnect_bt_addr = reconnect_bt_addr
        self._protocol = None
        self._transport = None
        self._adapter = None
        self._adapter_settings = {}

    async def connect(self) -> None:
        if os.geteuid() != 0:
            raise PermissionError("El modo Bluetooth requiere root. Usa ./run.sh.")

        make_protocol = controller_protocol_factory(
            Controller.PRO_CONTROLLER, spi_flash=FlashMemory()
        )

        def remember_protocol():
            # joycontrol crea el transporte antes de terminar el emparejamiento.
            self._protocol = make_protocol()
            return self._protocol

        if self._reconnect_bt_addr is None:
            self._adapter = HidDevice()
            interface = self._adapter.adapter.dbus_interface
            properties = self._adapter.properties
            for name in ("Alias", "Pairable", "Discoverable"):
                self._adapter_settings[name] = properties.Get(interface, name)
            log.info("Emparejamiento: abre «Cambiar el orden o el modo de sujeción».")
        else:
            log.info("Reconectando a la Switch %s.", self._reconnect_bt_addr)

        self._transport, self._protocol = await create_hid_server(
            remember_protocol, reconnect_bt_addr=self._reconnect_bt_addr
        )
        try:
            await asyncio.wait_for(self._protocol.get_controller_state().connect(), 20)
        except asyncio.TimeoutError as error:
            raise RuntimeError("La Switch no terminó de activar el mando.") from error

        await self.send_stick(0, 0)
        peer = self._transport.get_extra_info("peername")
        log.info("Mando listo en neutro. MAC para reconectar: %s.", peer[0])

    async def send_stick(self, x: float, y: float) -> None:
        state = self._protocol.get_controller_state()
        stick = state.l_stick_state
        if x == 0 and y == 0:
            stick.set_center()
        else:
            cal = stick.get_calibration()
            stick.set_h(_axis_value(x, cal.h_center, cal.h_max_below_center,
                                    cal.h_max_above_center))
            stick.set_v(_axis_value(y, cal.v_center, cal.v_max_below_center,
                                    cal.v_max_above_center))
        try:
            await asyncio.wait_for(state.send(), SEND_TIMEOUT_S)
        except asyncio.TimeoutError as error:
            raise RuntimeError("La conexión Bluetooth dejó de enviar informes.") from error

    async def close(self) -> None:
        try:
            if self._protocol is None:
                return

            transport = self._transport or self._protocol.transport
            try:
                if transport is not None and not transport.is_closing():
                    await self.send_stick(0, 0)
                    log.info("Joystick enviado a neutro (0, 0) antes de cerrar.")
                else:
                    self._protocol.get_controller_state().l_stick_state.set_center()
                    log.info("Joystick centrado localmente. Enlace Bluetooth inactivo.")
            except Exception:
                log.warning("No se pudo enviar el neutro a la Switch.", exc_info=True)
            finally:
                if transport is not None:
                    try:
                        await transport.close()
                        log.info("Conexión Bluetooth cerrada.")
                    except Exception:
                        log.warning("Error durante el cierre Bluetooth.", exc_info=True)
        finally:
            if self._adapter is not None:
                interface = self._adapter.adapter.dbus_interface
                for name, value in self._adapter_settings.items():
                    try:
                        self._adapter.properties.Set(interface, name, value)
                    except Exception:
                        log.warning("No se pudo restaurar %s del adaptador.", name)
