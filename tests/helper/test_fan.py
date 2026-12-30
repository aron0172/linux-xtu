import tempfile
import unittest
from pathlib import Path

from linux_xtu.helper.ops_fan import WATCHDOG_S, _control, _validate
from linux_xtu.helper.protocol import OpError


def w(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="ascii")


class FanControl(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.dev = self.root / "hwmon6"
        w(self.dev / "name", "nct6686\n")
        w(self.dev / "pwm1", "153\n")
        w(self.dev / "pwm1_enable", "2\n")
        w(self.dev / "fan_control_watchdog", "0\n")

    def test_full_speed_is_bounded_and_auto_restores(self):
        result = _control(self.root, 1, "full")
        self.assertEqual((result["pwm"], result["restore_after_s"]), (255, WATCHDOG_S))
        self.assertEqual((self.dev / "pwm1_enable").read_text().strip(), "1")
        self.assertEqual((self.dev / "pwm1").read_text().strip(), "255")
        self.assertEqual((self.dev / "fan_control_watchdog").read_text().strip(), str(WATCHDOG_S))
        restored = _control(self.root, 1, "auto")
        self.assertEqual(restored["mode"], "automatic")
        self.assertEqual((self.dev / "pwm1_enable").read_text().strip(), "2")
        self.assertEqual((self.dev / "fan_control_watchdog").read_text().strip(), "0")

    def test_does_not_take_over_manual_or_unbounded_driver(self):
        (self.dev / "pwm1_enable").write_text("1\n")
        with self.assertRaises(OpError) as caught:
            _control(self.root, 1, "full")
        self.assertEqual(caught.exception.detail["check"], "FAN_NOT_AUTOMATIC")
        (self.dev / "pwm1_enable").write_text("2\n")
        (self.dev / "fan_control_watchdog").unlink()
        with self.assertRaises(OpError) as caught:
            _control(self.root, 1, "full")
        self.assertEqual(caught.exception.detail["check"], "FAN_CONTROL_UNAVAILABLE")

    def test_auto_does_not_disarm_watchdog_for_another_manual_channel(self):
        (self.dev / "fan_control_watchdog").write_text("60\n")
        w(self.dev / "pwm2_enable", "1\n")
        _control(self.root, 1, "auto")
        self.assertEqual((self.dev / "fan_control_watchdog").read_text().strip(), "60")

    def test_request_validation(self):
        self.assertEqual(_validate({"channel": 8, "mode": "full"}), {"channel": 8, "mode": "full"})
        for args in ({"channel": 0, "mode": "full"}, {"channel": True, "mode": "full"}, {"channel": 1, "mode": "low"}, {"channel": 1, "mode": "auto", "duty": 0}):
            with self.assertRaises(OpError):
                _validate(args)


if __name__ == "__main__":
    unittest.main()
