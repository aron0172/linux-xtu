#!/usr/bin/env python3
"""Collect a read-only Linux hardware discovery report as JSON and Markdown."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]


def read(path: str | Path) -> str | None:
    try:
        return Path(path).read_text(errors="replace").strip()
    except (OSError, PermissionError):
        return None


def run(command: list[str], timeout: int = 15) -> dict:
    exe = shutil.which(command[0])
    if not exe:
        return {"available": False, "output": f"{command[0]} not installed"}
    try:
        p = subprocess.run([exe, *command[1:]], text=True, capture_output=True,
                           timeout=timeout, check=False)
        return {"available": True, "returncode": p.returncode,
                "output": (p.stdout + p.stderr).strip()}
    except (OSError, subprocess.TimeoutExpired) as e:
        return {"available": True, "error": str(e)}


def files(glob: str) -> list[dict]:
    result = []
    for p in sorted(Path("/").glob(glob.lstrip("/"))):
        if not p.is_file():
            continue
        item = {"path": str(p), "value": read(p)}
        result.append(item)
    return result


def collect() -> dict:
    dmi_names = ("sys_vendor", "product_name", "product_version", "board_vendor",
                 "board_name", "bios_vendor", "bios_version", "bios_date")
    dmi = {n: read(f"/sys/devices/virtual/dmi/id/{n}") for n in dmi_names}
    adapters = []
    for p in sorted(Path("/sys/bus/i2c/devices").glob("i2c-*")):
        if p.name[4:].isdigit():
            adapters.append({"name": p.name, "device": str(p.resolve()),
                             "name_file": read(p / "name"), "module": (p / "device/driver").resolve().name
                             if (p / "device/driver").exists() else None})
    sensors = []
    for hw in sorted(Path("/sys/class/hwmon").glob("hwmon*")):
        entry = {"name": read(hw / "name"), "path": str(hw.resolve()), "sensors": []}
        for p in sorted(hw.glob("*_input")):
            base = p.name.removesuffix("_input")
            label = read(hw / f"{base}_label") or base
            entry["sensors"].append({"label": label, "input": read(p),
                                     "max": read(hw / f"{base}_max"),
                                     "crit": read(hw / f"{base}_crit")})
        sensors.append(entry)
    sys.path.insert(0, str(ROOT / "src"))
    try:
        from linux_xtu.platform.preflight import preflight
        from linux_xtu.telemetry.mem import read_memory
        project = {"preflight": preflight().to_dict(), "memory": read_memory()}
    except Exception as e:  # diagnostic output should preserve host inventory even if optional project probes fail
        project = {"error": f"project telemetry probe failed: {type(e).__name__}: {e}"}
    return {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "system": {"hostname": platform.node(), "kernel": platform.release(),
                   "architecture": platform.machine(), "os_release": read("/etc/os-release")},
        "cpu": {"lscpu": run(["lscpu"]), "model_name": next((x.split(":", 1)[1].strip()
                 for x in (read("/proc/cpuinfo") or "").splitlines() if x.startswith("model name")), None),
                "msr_device_present": Path("/dev/cpu/0/msr").exists(),
                "msr_readable_by_current_user": os.access("/dev/cpu/0/msr", os.R_OK),
                "turbostat": run(["turbostat", "--Summary", "--quiet", "--num_iterations", "1"])},
        "motherboard": dmi,
        "memory": {"dmidecode": run(["dmidecode", "--type", "memory"]),
                   "proc_meminfo": read("/proc/meminfo")},
        "pci": run(["lspci", "-nn"]),
        "i2c_adapters": adapters,
        "hwmon": sensors,
        "kernel_modules": {m: run(["modinfo", m]) for m in
                           ("coretemp", "nct6775", "intel_rapl_msr", "i2c_i801", "i2c_designware_pci")},
        "linux_xtu": project,
        "safety": "Read-only collection. No I2C probing, register writes, firmware changes, or module loading.",
    }


def markdown(report: dict) -> str:
    d = report["motherboard"]
    lines = ["# Hardware discovery report", "", f"Generated: {report['generated_at']}", "",
             "## System", "", f"- Kernel: `{report['system']['kernel']}`",
             f"- CPU: {report['cpu']['model_name'] or 'unknown'}",
             f"- Board: {d.get('board_vendor')} {d.get('board_name')}",
             f"- BIOS: {d.get('bios_version')} ({d.get('bios_date')})",
             f"- MSR device: present={report['cpu']['msr_device_present']}, readable={report['cpu']['msr_readable_by_current_user']}",
             f"- I²C adapters exposed: {len(report['i2c_adapters'])}",
             f"- hwmon devices exposed: {len(report['hwmon'])}", "", "## DIMM details", "",
             report["memory"]["dmidecode"].get("output", "No output"), "",
             "## Linux XTU capability preflight", "",
             f"- Mode: `{report['linux_xtu'].get('preflight', {}).get('mode', 'unavailable')}`",
             f"- Write compatibility: `{next((c['reason'] for c in report['linux_xtu'].get('preflight', {}).get('checks', []) if c['name'] == 'write_compatibility'), 'unavailable')}`",
             f"- DDR5 live telemetry: `{report['linux_xtu'].get('memory', {}).get('reason', 'available' if report['linux_xtu'].get('memory', {}).get('available') else 'unavailable')}`", "",
             "## PCI devices", "", report["pci"].get("output", "No output"), "",
             "## Safety", "", report["safety"], ""]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--json", type=Path, default=ROOT / "reports/hardware-discovery.json")
    ap.add_argument("--markdown", type=Path, default=ROOT / "reports/hardware-discovery.md")
    args = ap.parse_args()
    report = collect()
    for path, content in ((args.json, json.dumps(report, indent=2) + "\n"),
                          (args.markdown, markdown(report))):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
        print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
