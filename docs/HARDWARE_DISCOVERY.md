# Hardware discovery: Core Ultra 7 270K Plus / ASRock Z890 Pro RS

Collected on the actual host, not inferred from the project brief.

## System

- CPU: Intel Core Ultra 7 270K Plus; family 6, model 198, stepping 2.
- Topology: 8 P-cores + 16 E-cores in four clusters of four; 24 logical CPUs, no SMT.
- Motherboard: ASRock Z890 Pro RS; AMI BIOS 3.40 dated 2026-09-15.
- OS/kernel: Ubuntu 26.04.1 LTS, Linux 7.0.0-48-generic, x86_64.
- Memory: `/proc/meminfo` reports 63,965,940 kB (about 61 GiB usable). DIMM manufacturer/part number, slot population, active data rate, and XMP profiles could not be read in this execution context.
- PCI inventory identifies the Intel Z890 LPC/eSPI controller (`8086:7f04`), SMBus (`8086:7f23`), Intel PCH I²C controllers (`8086:7f4c`, `8086:7f4e`), and the Arrow Lake-S host bridge (`8086:7d1a`).
- I²C devices are enumerated as Linux adapters. No address scan, raw SPD access, or I²C write was performed.

## Read-only checks on this host

- The Linux XTU topology reader successfully reports 8 P-cores and 16 E-cores. Live topology is used rather than importing 285K ratios or curves.
- `coretemp` returned CPU temperatures, including a package reading. After the user's forced `nct6683` probe, Linux bound the ASRock board's NCT6686D and exposed hwmon name `nct6686`; ACPI fan, NVMe, network and AMD GPU devices were also observed.
- `/dev/cpu/0/msr` exists but is root-only. The session cannot read it. No MSR mailbox or tuning write was attempted.
- `intel_rapl_msr` is installed in the kernel, but runtime powercap availability was not established here.
- The DDR5 MCHBAR reader uses read-only PCI configuration access and a fixed MMIO register whitelist. Its first host bridge config read returned a short read in this environment, so memory clock and timing data are unavailable from this run.
- SMBIOS type 17 raw DMI records are root-only here. `dmidecode` and the project’s DMI parser could not expose module identities. No elevated access was available because the process runs with `no new privileges`.

## Fan-controller feasibility

ASRock's board manual identifies an NCT6686D Super I/O connected to the board's fan headers. The installed kernel has the in-tree `nct6683` driver, which recognizes NCT6686D chips. Current Linux kernel documentation describes fan control on specific verified boards (including ASRock B850 Steel Legend WiFi), but does not list the Z890 Pro RS. Therefore this is a promising telemetry path, not evidence that the Pro RS's fan channels or control writes are supported.

The user's forced probe logged `Found NCT6686D or compatible chip at 0x2e:0xa20`, customer ID `0x163d`, and firmware 1.0 build 08/30/24. It bound `/sys/bus/platform/devices/nct6683.2592` and exposed `hwmon6` named `nct6686`. The captured fan inputs were fan1=768 RPM and fan2–fan8=0 RPM. These raw channels have no verified physical-header mapping. The kernel exposed `pwm1`–`pwm8` read-only and no `pwm*_enable` attributes. Customer ID `0x163d` is not in the kernel driver's documented fan-control list. Linux XTU reports that control is unavailable; no PWM writes were attempted.

## Fan control: Windows capability and Linux paths

The official ASRock Z890 Pro RS page advertises Fan-Tastic Tuning, and ASRock's Intel 800 Series software guide shows a fan selector and editable fan curve in A-Tuning. This establishes that the board firmware/controller can control fans; it does not document the interface A-Tuning uses. The Windows application may communicate through an ASRock-specific kernel driver. [ASRock product page](https://www.asrock.com/MB/Intel/Z890%20Pro%20RS/) · [ASRock Intel 800 Series software guide](https://download.asrock.com/Manual/Software/Intel%20Z890/Software_BIOS%20Setup%20Guide_English.pdf)

The current upstream `nct6683` source recognizes customer ID `0x163d` as an ASRock Z890 Pro-A family ID, but enables `pwm*_enable` fan control only for a separate allowlist that does not contain `0x163d`. The installed kernel on this host predates that identity entry, which explains the `force=1` warning; recognizing the ID upstream does not add fan control. [Upstream driver source](https://kernel.googlesource.com/pub/scm/linux/kernel/git/torvalds/linux.git/+/master/drivers/hwmon/nct6683.c) · [kernel fan-control documentation](https://www.kernel.org/doc/html/next/hwmon/nct6683.html)

There are two open-source driver leads:

- [Fred78290/nct6687d](https://github.com/Fred78290/nct6687d) has an ASRock NCT6686D curve-based mode. Its documentation says the mode can be forced for other ASRock NCT6686D boards, and describes restoring the saved curve/control mode on automatic-mode request, driver unload, or watchdog expiry. Its listed tested ASRock board is B850I Lightning WiFi, not Z890 Pro RS. It conflicts with the in-kernel `nct6683` driver, so testing it requires replacing/unloading the current module and installing an out-of-tree kernel module.
- [branchmispredictor/asrock-nct6683](https://github.com/branchmispredictor/asrock-nct6683) adds PWM writes for a handful of ASRock boards, but its listed boards also omit Z890 Pro RS.

This means Linux fan control looks technically achievable through an open driver, but this exact board/firmware combination is not yet validated. Linux XTU now has a narrow integration for drivers that expose the standard `pwmN_enable`/`pwmN` hwmon files plus `fan_control_watchdog`: it can request full speed for 60 seconds, after which the driver restores its saved automatic state, and it can request automatic mode immediately. The UI requires an in-place confirmation for the full-speed test. It refuses to enable this path without the driver's watchdog attribute. No external driver has been installed and no PWM value has been written on this host.

## Tuning feasibility and compatibility

The upstream Linux XTU source is built for Arrow Lake-S and contains guarded CPU controls. Its documented reference validation is a Core Ultra 9 285K on an ASRock Z890 Steel Legend WiFi with BIOS 3.40. The presence of the same family/model on this 270K Plus does not prove that the undocumented mailbox behaves identically. The Z890 Pro RS is also a different board from the validated reference.

For that reason, a new preflight check requires the full CPU model, board and BIOS tuple to be explicitly validated before enabling the write helper. This machine is identified accurately but remains read-only. To move it to a writable status, add hardware evidence for this exact SKU and board, review every relevant register and limit against authoritative sources, then validate with a controlled plan and per-operation user confirmation. This discovery task did not perform those experiments.

DDR5 clock/timing telemetry is read-only. The existing MCHBAR implementation documents Intel register-map basis and a fixed address whitelist. No Linux memory configuration write path exists in the project; XMP and timing changes remain UEFI settings that require reboot and memory training. SPD/XMP content must not be presented as the active operating configuration.

## Reproduce the report

From the repository checkout:

```sh
python3 tools/lnx/discover_hardware.py
```

The script writes JSON and Markdown under `reports/`. It reads sysfs/procfs and invokes inventory tools if installed. It does not load modules, scan I²C addresses, write registers, or modify firmware.

## Sources

- [Intel Core Ultra 7 270K Plus specifications](https://www.intel.com/content/www/us/en/products/sku/245692/intel-core-ultra-7-processor-270k-plus-36m-cache-up-to-5-50-ghz/specifications.html)
- [ASRock Z890 Pro RS product page](https://www.asrock.com/MB/Intel/Z890%20Pro%20RS/)
- [ASRock Z890 Pro RS manual](https://download.asrock.com/Manual/Z890%20Pro%20RS.pdf)
- [Linux `nct6683` hwmon documentation](https://www.kernel.org/doc/html/next/hwmon/nct6683.html) — supported NCT6686D chips and board-specific fan-control coverage.
- [Linux XTU upstream source and documentation](https://github.com/xyehya/linux-xtu)
- [Intel Linux kernel hwmon documentation](https://docs.kernel.org/hwmon/)
