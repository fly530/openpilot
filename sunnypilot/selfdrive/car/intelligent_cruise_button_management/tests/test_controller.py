from types import SimpleNamespace

from cereal import custom
from openpilot.sunnypilot.selfdrive.car.intelligent_cruise_button_management.controller import IntelligentCruiseButtonManagement

Source = custom.LongitudinalPlanSP.LongitudinalPlanSource


def make():
  icbm = IntelligentCruiseButtonManagement(SimpleNamespace(), SimpleNamespace(pcmCruiseSpeed=False))
  icbm.is_metric = True
  return icbm


def target(icbm, source, v_target_kph, cluster_kph, driver_pressed=False):
  CS = SimpleNamespace(cruiseState=SimpleNamespace(speedCluster=cluster_kph / 3.6))
  LP_SP = SimpleNamespace(longitudinalPlanSource=source, vTarget=v_target_kph / 3.6)
  if driver_pressed:
    icbm.v_restore_cluster = None  # what run() does when the driver's buttons make it not ready
  icbm.update_calculations(CS, LP_SP)
  return icbm.v_target


class TestIcbmController:
  def test_driver_set_speed_is_not_pulled_back(self):
    # the planner's own cruise value lags behind the driver's presses; ICBM must not chase it
    assert target(make(), Source.cruise, 78.5, 95) == 95

  def test_curve_slowdown_then_restore(self):
    icbm = make()
    assert target(icbm, Source.sccMap, 70, 95) == 70
    assert icbm.v_restore_cluster == 95
    assert target(icbm, Source.cruise, 95, 70) == 95
    assert target(icbm, Source.cruise, 95, 85) == 95
    assert target(icbm, Source.cruise, 95, 95) == 95
    assert icbm.v_restore_cluster is None

  def test_driver_change_cancels_restore(self):
    icbm = make()
    target(icbm, Source.sccVision, 70, 95)
    assert target(icbm, Source.cruise, 95, 70, driver_pressed=True) == 70
