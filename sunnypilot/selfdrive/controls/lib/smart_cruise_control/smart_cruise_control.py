"""
Copyright (c) 2021-, Haibin Wen, sunnypilot, and a number of other contributors.

This file is part of sunnypilot and is licensed under the MIT License.
See the LICENSE.md file in the root directory for more details.
"""
import cereal.messaging as messaging
from openpilot.sunnypilot.selfdrive.controls.lib.smart_cruise_control.vision_controller import SmartCruiseControlVision
from openpilot.sunnypilot.selfdrive.controls.lib.smart_cruise_control.map_controller import DEFAULT_DECEL_PROFILE, DecelProfile, \
  SmartCruiseControlMap
from opendbc.car import structs
from opendbc.car.common.conversions import Conversions as CV

# Stock ACC followed through its set speed buttons (ICBM), per brand
ICBM_DECEL_PROFILES = {
  # 5 km/h per press, a press every 0.5 s. The ACC deceleration and reaction are estimates still to be
  # measured: coasting alone was only -0.1 to -0.3 m/s^2 at 60-90 km/h on a V40.
  "volvo": DecelProfile(accel=-0.6, response_time=1.0, step=5 * CV.KPH_TO_MS, step_time=0.5),
}


def get_decel_profile(CP: structs.CarParams, CP_SP: structs.CarParamsSP) -> DecelProfile:
  icbm = not CP.openpilotLongitudinalControl and not CP_SP.pcmCruiseSpeed
  return ICBM_DECEL_PROFILES.get(CP.brand, DEFAULT_DECEL_PROFILE) if icbm else DEFAULT_DECEL_PROFILE


class SmartCruiseControl:
  def __init__(self, decel_profile: DecelProfile = DEFAULT_DECEL_PROFILE):
    self.vision = SmartCruiseControlVision()
    self.map = SmartCruiseControlMap(decel_profile)

  def update(self, sm: messaging.SubMaster, long_enabled: bool, long_override: bool, v_ego: float, a_ego: float, v_cruise: float) -> None:
    self.map.update(long_enabled, long_override, v_ego, a_ego, v_cruise)
    self.vision.update(sm, long_enabled, long_override, v_ego, a_ego, v_cruise)
