// Reads what the connected Mitsubishi indoor unit can do, for the esp105 board.
// Copyright 2026 Jeff Hamilton. SPDX-License-Identifier: Apache-2.0

#include "cn105_caps.h"

#include <cmath>
#include <cstring>

#include "esphome/core/hal.h"
#include "esphome/core/alloc_helpers.h"
#include "esphome/core/helpers.h"
#include "esphome/core/log.h"

namespace esphome::cn105_caps {

static const char *const TAG = "cn105_caps";

static constexpr uint8_t kStart = 0xFC;
static constexpr uint8_t kInfoResponse = 0x62;
static constexpr uint8_t kIdentifyRequest = 0x5B;
static constexpr uint8_t kIdentifyResponse = 0x7B;
static constexpr uint8_t kBaseCapabilities = 0xC9;

// Wait this long after the link comes up, then for this much silence on the UART (the CN105
// component polls in bursts every couple of seconds), before sending the request.
static constexpr uint32_t kSettleMs = 5000;
static constexpr uint32_t kQuietMs = 400;
static constexpr uint32_t kReplyTimeoutMs = 1500;

static uint8_t checksum(const uint8_t *bytes, size_t len) {
  uint8_t sum = 0;
  for (size_t i = 0; i < len; i++)
    sum += bytes[i];
  return static_cast<uint8_t>(kStart - sum);
}

void Cn105Caps::publish_(text_sensor::TextSensor *sensor, const std::string &text) {
  if (sensor != nullptr && (!sensor->has_state() || sensor->state != text))
    sensor->publish_state(text);
}

void Cn105Caps::setup() {
  this->uart_->add_debug_callback([this](uart::UARTDirection direction, uint8_t byte) { this->on_byte_(direction, byte); });
  const std::string waiting = "waiting for the heat pump";
  publish_(this->reply_sensor_, waiting);
  publish_(this->modes_sensor_, waiting);
  publish_(this->fan_sensor_, waiting);
  publish_(this->setpoints_sensor_, waiting);
  publish_(this->half_degrees_sensor_, waiting);
  publish_(this->features_sensor_, waiting);
  this->publish_vanes_();
}

void Cn105Caps::dump_config() {
  ESP_LOGCONFIG(TAG, "CN105 capabilities reader (0xC9 request plus settings replies)");
}

void Cn105Caps::on_byte_(uart::UARTDirection direction, uint8_t byte) {
  this->last_activity_ms_ = millis();
  if (direction != uart::UART_DIRECTION_RX)
    return;
  if (this->len_ > kHeaderLen && this->len_ == kHeaderLen + this->buf_[4] + 1)
    this->len_ = 0;  // previous frame done
  if (this->len_ == 0 && byte != kStart)
    return;
  this->buf_[this->len_++] = byte;
  if (this->len_ == kHeaderLen && (this->buf_[2] != 0x01 || this->buf_[3] != 0x30 || this->buf_[4] > 16)) {
    this->len_ = 0;
    return;
  }
  if (this->len_ > kHeaderLen && this->len_ == kHeaderLen + this->buf_[4] + 1) {
    if (checksum(this->buf_, this->len_ - 1) == this->buf_[this->len_ - 1])
      this->handle_frame_(this->buf_[1], this->buf_ + kHeaderLen, this->buf_[4]);
  }
}

void Cn105Caps::handle_frame_(uint8_t type, const uint8_t *data, size_t len) {
  if (type == kInfoResponse) {
    if (this->responses_++ == 0)
      this->link_up_ms_ = millis();
    if (len >= 12 && data[0] == 0x02) {  // settings
      const bool half = data[11] != 0x00 && data[11] != 0x80;
      publish_(this->half_degrees_sensor_,
               half ? "yes (the unit reports its setpoint in half degrees)" : "no (whole degrees only)");
      const int8_t horizontal = data[10] != 0 ? 1 : 0;
      if (horizontal != this->horizontal_vane_) {
        this->horizontal_vane_ = horizontal;
        this->publish_vanes_();
      }
    }
  } else if (type == kIdentifyResponse && len >= 1 && data[0] == kBaseCapabilities) {
    this->decode_capabilities_(data, len);
    this->probe_ = Probe::DONE;
  }
}

void Cn105Caps::send_probe_(uint8_t payload_len) {
  uint8_t packet[kMaxPacket] = {kStart, kIdentifyRequest, 0x01, 0x30, payload_len};
  packet[kHeaderLen] = kBaseCapabilities;
  packet[kHeaderLen + payload_len] = checksum(packet, kHeaderLen + payload_len);
  this->uart_->write_array(packet, kHeaderLen + payload_len + 1);
  this->probe_sent_ms_ = millis();
  ESP_LOGI(TAG, "Asked the unit for its capabilities (0x5B C9, %u-byte request)", payload_len);
}

void Cn105Caps::loop() {
  const uint32_t now = millis();
  switch (this->probe_) {
    case Probe::WAIT_LINK:
      if (this->responses_ >= 3 && now - this->link_up_ms_ >= kSettleMs)
        this->probe_ = Probe::WAIT_QUIET;
      break;
    case Probe::WAIT_QUIET:
      if (now - this->last_activity_ms_ >= kQuietMs) {
        // The notes don't give the request length: try the one-byte form, then a full 16 bytes.
        this->attempt_++;
        this->send_probe_(this->attempt_ == 1 ? 1 : 16);
        this->probe_ = Probe::WAIT_REPLY;
      }
      break;
    case Probe::WAIT_REPLY:
      if (now - this->probe_sent_ms_ >= kReplyTimeoutMs) {
        if (this->attempt_ < 2) {
          this->probe_ = Probe::WAIT_QUIET;
        } else {
          ESP_LOGW(TAG, "No reply to the capabilities request; this unit may not support it");
          const std::string none = "not reported (no reply to 0xC9)";
          publish_(this->reply_sensor_, "no reply to 0xC9 (tried 1- and 16-byte requests)");
          publish_(this->modes_sensor_, none);
          publish_(this->fan_sensor_, none);
          publish_(this->setpoints_sensor_, none);
          publish_(this->features_sensor_, none);
          this->probe_ = Probe::DONE;
          this->publish_vanes_();
        }
      }
      break;
    case Probe::DONE:
      break;
  }
}

std::string Cn105Caps::temperature_range_(uint8_t min_byte, uint8_t max_byte) const {
  const float lo = (min_byte - 128) / 2.0f, hi = (max_byte - 128) / 2.0f;
  std::string text = str_sprintf("%g–%g °C", lo, hi);
  if (this->fahrenheit_ != nullptr && this->fahrenheit_->state)
    text += str_sprintf(" (%.0f–%.0f °F)", std::round(lo * 1.8f + 32.0f), std::round(hi * 1.8f + 32.0f));
  return text;
}

void Cn105Caps::decode_capabilities_(const uint8_t *d, size_t len) {
  std::string hex;
  for (size_t i = 0; i < len; i++)
    hex += str_sprintf(i ? " %02X" : "%02X", d[i]);
  ESP_LOGI(TAG, "Capabilities reply (%u-byte request): %s", this->attempt_ == 1 ? 1 : 16, hex.c_str());
  publish_(this->reply_sensor_, hex);
  if (len < 10) {
    publish_(this->modes_sensor_, "reply too short to decode");
    return;
  }
  const uint8_t b6 = d[6], b7 = d[7], b8 = d[8], b9 = d[9];

  std::string modes = "Cool";
  if (!(b7 & 0x02))
    modes += ", Heat";
  if (!(b8 & 0x01))
    modes += ", Dry";
  if (!(b8 & 0x02))
    modes += ", Fan";
  if (b6 & 0x80)
    modes += ", Auto";
  publish_(this->modes_sensor_, modes);

  // Fan speed count is spread over three bits.
  const int raw = ((b7 & 0x10) >> 2) + ((b8 & 0x08) >> 2) + ((b9 & 0x02) >> 1);
  int speeds = -1;
  switch (raw) {
    case 1: speeds = 1; break;
    case 2: speeds = 2; break;
    case 0: speeds = 3; break;
    case 4: speeds = 4; break;
    case 6: speeds = 5; break;
    default: break;
  }
  std::string fan = speeds > 0 ? str_sprintf("%d speeds", speeds) : str_sprintf("unknown (code %d)", raw);
  fan += (b8 & 0x10) ? ", no auto" : ", plus auto";
  publish_(this->fan_sensor_, fan);

  if ((b8 & 0x04) && len >= 16) {
    publish_(this->setpoints_sensor_, "cool/dry " + this->temperature_range_(d[10], d[11]) + ", heat " +
                                          this->temperature_range_(d[12], d[13]) + ", auto " +
                                          this->temperature_range_(d[14], d[15]));
  } else {
    publish_(this->setpoints_sensor_, "standard (no extended ranges reported)");
  }

  std::string features;
  auto add = [&features](bool on, const char *name) {
    if (!on)
      return;
    if (!features.empty())
      features += ", ";
    features += name;
  };
  add(b6 & 0x08, "i-see sensor");
  add(b6 & 0x40, "touch-flow");
  add(b8 & 0x20, "installer settings");
  add(b8 & 0x40, "test mode");
  add(b8 & 0x80, "dry setpoint");
  add(b9 & 0x01, "status display");
  add(b9 & 0x20, "outside temperature (unconfirmed bit)");
  publish_(this->features_sensor_, features.empty() ? "none reported" : features);

  this->have_caps_ = true;
  this->vertical_vane_ = b7 & 0x20;
  this->vane_swing_ = b7 & 0x40;
  this->publish_vanes_();
}

void Cn105Caps::publish_vanes_() {
  std::string text;
  if (this->have_caps_) {
    text = this->vertical_vane_ ? "vertical" : "no vertical";
    if (this->vane_swing_)
      text += ", swing";
  } else if (this->probe_ == Probe::DONE) {
    text = "vertical unknown";
  } else {
    text = "vertical: waiting";
  }
  switch (this->horizontal_vane_) {
    case 1: text += "; horizontal reported"; break;
    case 0: text += "; no horizontal"; break;
    default: text += "; horizontal: waiting"; break;
  }
  publish_(this->vanes_sensor_, text);
}

}  // namespace esphome::cn105_caps
