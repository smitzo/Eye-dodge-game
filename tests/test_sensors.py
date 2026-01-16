from eye_dodge.sensors import SensorConfig, SensorController


def test_sensor_controller_stays_off_when_disabled():
    controller = SensorController(SensorConfig(800, 600, enabled=False))
    controller.start()
    snapshot = controller.snapshot()
    assert not snapshot.enabled
    assert not snapshot.active
    assert snapshot.source == "off"
