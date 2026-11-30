# Reads what the connected Mitsubishi indoor unit can do, for the esp105 board.
# Copyright 2026 Jeff Hamilton. SPDX-License-Identifier: Apache-2.0
#
# Listens to the heat pump UART (the CN105 component keeps every byte), sends one 0xC9
# capabilities request once the link is up, and publishes what it learns as text sensors.

import esphome.codegen as cg
from esphome.components import switch, text_sensor, uart
import esphome.config_validation as cv
from esphome.const import CONF_ID, ENTITY_CATEGORY_DIAGNOSTIC

CODEOWNERS = []
DEPENDENCIES = ["uart"]
AUTO_LOAD = ["text_sensor"]

CONF_UART_ID = "uart_id"
CONF_FAHRENHEIT_ID = "fahrenheit_id"

cn105_caps_ns = cg.esphome_ns.namespace("cn105_caps")
Cn105Caps = cn105_caps_ns.class_("Cn105Caps", cg.Component)

# key: (setter, icon)
SENSORS = {
    "reply": ("set_reply_sensor", "mdi:message-reply-text"),
    "modes": ("set_modes_sensor", "mdi:thermostat-cog"),
    "fan_speeds": ("set_fan_sensor", "mdi:fan"),
    "vanes": ("set_vanes_sensor", "mdi:arrow-oscillating"),
    "setpoint_ranges": ("set_setpoints_sensor", "mdi:thermometer-lines"),
    "half_degrees": ("set_half_degrees_sensor", "mdi:decimal"),
    "features": ("set_features_sensor", "mdi:format-list-checks"),
}

CONFIG_SCHEMA = cv.Schema(
    {
        cv.GenerateID(): cv.declare_id(Cn105Caps),
        cv.Required(CONF_UART_ID): cv.use_id(uart.UARTComponent),
        cv.Optional(CONF_FAHRENHEIT_ID): cv.use_id(switch.Switch),
        **{
            cv.Optional(key): text_sensor.text_sensor_schema(
                entity_category=ENTITY_CATEGORY_DIAGNOSTIC, icon=icon
            )
            for key, (_, icon) in SENSORS.items()
        },
    }
).extend(cv.COMPONENT_SCHEMA)


async def to_code(config):
    # The UART calls back for every byte it sends or receives only with the debugger enabled.
    cg.add_define("USE_UART_DEBUGGER")
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)
    cg.add(var.set_uart(await cg.get_variable(config[CONF_UART_ID])))
    if CONF_FAHRENHEIT_ID in config:
        cg.add(var.set_fahrenheit(await cg.get_variable(config[CONF_FAHRENHEIT_ID])))
    for key, (setter, _) in SENSORS.items():
        if key in config:
            sens = await text_sensor.new_text_sensor(config[key])
            cg.add(getattr(var, setter)(sens))
