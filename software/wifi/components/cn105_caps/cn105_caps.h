// Reads what the connected Mitsubishi indoor unit can do, for the esp105 board.
// Copyright 2026 Jeff Hamilton. SPDX-License-Identifier: Apache-2.0
//
// Two sources:
//  - The 0xC9 "base capabilities" identify request (packet type 0x5B, answered with 0x7B).
//    Sent once, between the CN105 component's polls, after the link is up. The reply layout
//    follows the muart-group protocol notes:
//    https://muart-group.github.io/developer/it-protocol/0x7B-identify-response/0xC9-base-capabilities
//  - The settings replies (0x62, code 0x02) the CN105 component polls anyway: byte 11 says
//    whether the unit takes half-degree setpoints, byte 10 whether it reports a horizontal vane.
//
// It only listens to the UART through the debug callback, so the CN105 component still gets
// every byte. The 0x7B reply makes that component log a reconnect and resync, which costs one
// poll cycle.

#pragma once

#include <cstddef>
#include <cstdint>
#include <string>

#include "esphome/components/switch/switch.h"
#include "esphome/components/text_sensor/text_sensor.h"
#include "esphome/components/uart/uart_component.h"
#include "esphome/core/component.h"

namespace esphome::cn105_caps {

class Cn105Caps : public Component {
 public:
  void setup() override;
  void loop() override;
  void dump_config() override;
  float get_setup_priority() const override { return setup_priority::DATA; }

  void set_uart(uart::UARTComponent *uart) { this->uart_ = uart; }
  void set_fahrenheit(switch_::Switch *sw) { this->fahrenheit_ = sw; }
  void set_reply_sensor(text_sensor::TextSensor *s) { this->reply_sensor_ = s; }
  void set_modes_sensor(text_sensor::TextSensor *s) { this->modes_sensor_ = s; }
  void set_fan_sensor(text_sensor::TextSensor *s) { this->fan_sensor_ = s; }
  void set_vanes_sensor(text_sensor::TextSensor *s) { this->vanes_sensor_ = s; }
  void set_setpoints_sensor(text_sensor::TextSensor *s) { this->setpoints_sensor_ = s; }
  void set_half_degrees_sensor(text_sensor::TextSensor *s) { this->half_degrees_sensor_ = s; }
  void set_features_sensor(text_sensor::TextSensor *s) { this->features_sensor_ = s; }

 protected:
  static constexpr size_t kHeaderLen = 5;
  static constexpr size_t kMaxPacket = kHeaderLen + 16 + 1;

  enum class Probe { WAIT_LINK, WAIT_QUIET, WAIT_REPLY, DONE };

  void on_byte_(uart::UARTDirection direction, uint8_t byte);
  void handle_frame_(uint8_t type, const uint8_t *data, size_t len);
  void send_probe_(uint8_t payload_len);
  void decode_capabilities_(const uint8_t *data, size_t len);
  void publish_vanes_();
  std::string temperature_range_(uint8_t min_byte, uint8_t max_byte) const;
  static void publish_(text_sensor::TextSensor *sensor, const std::string &text);

  uart::UARTComponent *uart_{nullptr};
  switch_::Switch *fahrenheit_{nullptr};
  text_sensor::TextSensor *reply_sensor_{nullptr};
  text_sensor::TextSensor *modes_sensor_{nullptr};
  text_sensor::TextSensor *fan_sensor_{nullptr};
  text_sensor::TextSensor *vanes_sensor_{nullptr};
  text_sensor::TextSensor *setpoints_sensor_{nullptr};
  text_sensor::TextSensor *half_degrees_sensor_{nullptr};
  text_sensor::TextSensor *features_sensor_{nullptr};

  // Received-frame assembly
  uint8_t buf_[kMaxPacket]{};
  size_t len_{0};

  // Probe state
  Probe probe_{Probe::WAIT_LINK};
  uint8_t attempt_{0};
  uint32_t last_activity_ms_{0};
  uint32_t link_up_ms_{0};
  uint32_t probe_sent_ms_{0};
  uint32_t responses_{0};

  // What the 0xC9 reply said about vanes, and what the settings replies say
  bool have_caps_{false};
  bool vertical_vane_{false};
  bool vane_swing_{false};
  int8_t horizontal_vane_{-1};  // -1 unknown, 0 not reported, 1 reported
};

}  // namespace esphome::cn105_caps
