// Celsius/Fahrenheit helpers for esp105.yaml.
// Copyright 2026 Jeff Hamilton. SPDX-License-Identifier: Apache-2.0
//
// Mitsubishi remotes set the indoor unit in half degrees Celsius, and a remote showing
// Fahrenheit maps each whole degree to a fixed Celsius value (72 F is 22.5 C, not 22.2 C).
// This is the CN105 component's "standard" fahrenheit_compatibility table, and the lookups
// round the same way it does (FahrenheitSupport in its localization.h), so a setpoint chosen
// in Fahrenheit here reads back as the same Fahrenheit on the remote and in Home Assistant.

#pragma once

#include <cmath>
#include <cstddef>

namespace esp105 {

struct FahrenheitStep {
  float f;
  float c;
};

static constexpr FahrenheitStep kFahrenheitTable[] = {
    {61, 16.0f}, {62, 16.5f}, {63, 17.0f}, {64, 17.5f}, {65, 18.0f}, {66, 18.5f}, {67, 19.0f},
    {68, 20.0f}, {69, 21.0f}, {70, 21.5f}, {71, 22.0f}, {72, 22.5f}, {73, 23.0f}, {74, 23.5f},
    {75, 24.0f}, {76, 24.5f}, {77, 25.0f}, {78, 25.5f}, {79, 26.0f}, {80, 26.5f}, {81, 27.0f},
    {82, 27.5f}, {83, 28.0f}, {84, 28.5f}, {85, 29.0f}, {86, 29.5f}, {87, 30.0f}, {88, 30.5f},
};
static constexpr size_t kFahrenheitSteps = sizeof(kFahrenheitTable) / sizeof(kFahrenheitTable[0]);

// A whole-degree Fahrenheit setpoint to the Celsius value a Mitsubishi remote would send.
inline float mitsubishi_f_to_c(float f) {
  const FahrenheitStep *best = &kFahrenheitTable[0];
  for (const auto &step : kFahrenheitTable) {
    if (std::fabs(step.f - f) < std::fabs(best->f - f))
      best = &step;
  }
  return best->c;
}

// A Celsius setpoint or room temperature to the whole Fahrenheit degree a Mitsubishi remote
// would show. Halfway between two table entries (19.5 C, 20.5 C) it takes the upper one, as
// the component does. Outside the table it converts exactly, then rounds to a whole degree.
inline float mitsubishi_c_to_f(float c) {
  if (std::isnan(c))
    return NAN;
  if (c < kFahrenheitTable[0].c - 0.25f || c > kFahrenheitTable[kFahrenheitSteps - 1].c + 0.25f)
    return std::round(c * 1.8f + 32.0f);
  const FahrenheitStep *best = &kFahrenheitTable[0];
  for (const auto &step : kFahrenheitTable) {
    if (std::fabs(step.c - c) <= std::fabs(best->c - c))  // <=: ties go to the later, warmer entry
      best = &step;
  }
  return best->f;
}

}  // namespace esp105
