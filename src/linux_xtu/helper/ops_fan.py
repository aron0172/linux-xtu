"""A bounded hwmon fan-control probe for drivers with their own restore watchdog.

Only the Linux hwmon ABI is used. Linux XTU never writes controller registers: a temporary full-speed command requires
``pwmN_enable`` plus the driver's ``fan_control_watchdog`` attribute. The driver owns the restore-to-automatic action.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from .ops import OpContext, OpSpec, _only, audit_event
from .protocol import BAD_REQUEST, REFUSED, OpError

WATCHDOG_S = 60
PWM_FULL = 255


def _validate(args: dict[str, Any]) -> dict[str, Any]:
    _only(args, {"channel", "mode"})
    channel, mode = args.get("channel"), args.get("mode")
    if type(channel) is not int or not 1 <= channel <= 8:
        raise OpError(BAD_REQUEST, "'channel' must be an integer from 1 to 8")
    if mode not in ("full", "auto"):
        raise OpError(BAD_REQUEST, "'mode' must be 'full' or 'auto'")
    return {"channel": channel, "mode": mode}


def _read_int(path: Path) -> int:
    try:
        return int(path.read_text(encoding="ascii").strip())
    except (OSError, ValueError) as exc:
        raise OpError(REFUSED, f"cannot read {path.name}: {exc}", {"check": "FAN_READ"}) from None


def _write_int(path: Path, value: int) -> None:
    try:
        path.write_text(f"{value}\n", encoding="ascii")
    except OSError as exc:
        raise OpError(REFUSED, f"cannot write {path.name}: {exc}", {"check": "FAN_WRITE"}) from None


def _nct_devices(root: Path) -> list[Path]:
    try:
        devices = sorted(root.iterdir(), key=lambda p: p.name)
    except OSError:
        return []
    found = []
    for dev in devices:
        try:
            if (dev / "name").read_text(encoding="ascii").strip() == "nct6686":
                found.append(dev)
        except OSError:
            continue
    return found


def _control(root: Path, channel: int, mode: str) -> dict[str, Any]:
    devices = _nct_devices(root)
    if len(devices) != 1:
        raise OpError(REFUSED, "fan control requires exactly one NCT6686 hwmon device", {"check": "FAN_DEVICE", "devices": len(devices)})
    dev = devices[0]
    pwm = dev / f"pwm{channel}"
    enable = dev / f"pwm{channel}_enable"
    watchdog = dev / "fan_control_watchdog"
    missing = [p.name for p in (pwm, enable, watchdog) if not p.is_file()]
    if missing:
        raise OpError(REFUSED, "the NCT6686 driver does not expose bounded fan control (missing " + ", ".join(missing) + ")",
                      {"check": "FAN_CONTROL_UNAVAILABLE", "missing": missing})
    current = _read_int(enable)
    if mode == "full":
        if current != 2:
            raise OpError(REFUSED, f"fan{channel} is not in automatic mode (pwm{channel}_enable={current}); refusing to take over another manual controller",
                          {"check": "FAN_NOT_AUTOMATIC", "enable": current})
        # Set the driver's bounded lease before handing over a fan. The driver restores the saved BIOS/EC state at expiry.
        _write_int(watchdog, WATCHDOG_S)
        try:
            _write_int(enable, 1)
            _write_int(pwm, PWM_FULL)
            landed_mode, landed_pwm = _read_int(enable), _read_int(pwm)
            if landed_mode != 1 or landed_pwm != PWM_FULL:
                raise OpError(REFUSED, f"fan{channel} full-speed request did not read back (mode {landed_mode}, PWM {landed_pwm})",
                              {"check": "FAN_READBACK", "enable": landed_mode, "pwm": landed_pwm})
        except Exception:
            # Keep the watchdog armed if any part of the manual switch failed; it can still return the saved state.
            try:
                _write_int(enable, 2)
            except Exception:
                pass
            raise
        return {"channel": channel, "mode": "manual", "pwm": landed_pwm, "restore_after_s": WATCHDOG_S, "device": dev.name}

    _write_int(enable, 2)
    landed_mode = _read_int(enable)
    if landed_mode != 2:
        raise OpError(REFUSED, f"fan{channel} did not return to automatic mode (read back {landed_mode})", {"check": "FAN_READBACK", "enable": landed_mode})
    manual = []
    for en in sorted(dev.glob("pwm*_enable")):
        try:
            if _read_int(en) == 1:
                manual.append(en.name)
        except OpError:
            manual.append(en.name)  # unknown means do not disarm the global watchdog
    if not manual:
        _write_int(watchdog, 0)
    return {"channel": channel, "mode": "automatic", "watchdog_armed": bool(manual), "device": dev.name}


def _handler(helper: Any, ctx: OpContext, args: dict[str, Any]) -> dict[str, Any]:
    if helper.cfg.simulator:
        raise OpError(REFUSED, "fan control is unavailable in the simulator", {"check": "FAN_SIMULATOR"})
    channel, mode = args["channel"], args["mode"]
    audit_event(helper, "fan_control_attempt", stage="before_write", channel=channel, mode=mode,
                pwm=PWM_FULL if mode == "full" else None, restore_after_s=WATCHDOG_S if mode == "full" else None)
    try:
        result = _control(Path(helper.cfg.hwmon_root), channel, mode)
    except OpError as exc:
        audit_event(helper, "fan_control_result", stage="refused_or_failed", channel=channel, mode=mode, check=(exc.detail or {}).get("check"), detail=exc.message)
        raise
    audit_event(helper, "fan_control_result", stage="readback", **result)
    return result


def fan_ops() -> list[OpSpec]:
    return [OpSpec("fan.control", _handler, _validate, slow=True, mutates=True)]

