# Hardware support matrix

Status is for the inspected machine: Intel Core Ultra 7 270K Plus, ASRock Z890 Pro RS, BIOS 3.40, Ubuntu 26.04.1, kernel 7.0.0-48-generic. “Supported and tested” refers only to the stated read-only inventory or telemetry path. It does not certify performance or tuning safety.

| Feature | Classification | Evidence and limits |
|---|---|---|
| CPU and P/E topology | Supported and tested (read-only) | 8 P-cores and 16 E-cores in four clusters, from live Linux topology. CPU is family 6/model 198, stepping 2. |
| Per-core temperature | Supported and tested (read-only) | `coretemp` hwmon was read successfully. |
| Effective frequency, requested VID, MSR limit reasons | Read-only; root required | Sampler code has read-only MSR allowlists. This session cannot read root-only MSR interfaces, so the exact live values were unavailable. VID is a requested value, not measured rail voltage. |
| Package power | Read-only; requires a working powercap/RAPL endpoint or root MSR access | The kernel module is installed; runtime package power was not validated in this session. |
| CPU ratios, voltage curves, undervolting, PL1/PL2 and current limits | Requires exact hardware validation; disabled on this host | The project has a guarded Arrow Lake-S write implementation. Only its reference 285K + Z890 Steel Legend WiFi + BIOS 3.40 tuple is validated. The target 270K Plus + Z890 Pro RS + BIOS 3.40 is explicitly read-only. |
| DDR5 memory clock and timings | Read-only; root required; unavailable here | The project has an MCHBAR reader restricted to a compiled register whitelist, based on Intel document 835538. This host returned a short read from PCI configuration space, so no memory values were reported. |
| DIMM and SPD identification | Read-only; root required; unavailable here | SMBIOS type 17 raw entries are root-only in this execution environment. No SMBus scan or direct SPD transaction was attempted. |
| DDR5 memory configuration | Requires BIOS/reboot; Linux live writes unsupported | The repository exposes no live write path for memory configuration. XMP/SPD profiles are not the trained active memory settings. |
| Motherboard/VRM sensors | Partially available; not platform validated | User loaded `nct6683 force=1`. The kernel recognized NCT6686D at `0x2e:0xa20`, customer ID `0x163d`, firmware 1.0 build 08/30/24, and bound a device. Hwmon reports the chip name `nct6686`. Fan telemetry is read; voltage inputs remain hidden unless individually validated. |
| Board fan speeds | Read-only telemetry available; physical headers unmapped | The forced probe exposed eight `fan*_input` channels on `nct6686`: fan1 reported 768 RPM and fan2–fan8 reported 0 RPM in the captured sample. These channel numbers are not mapped to motherboard headers. |
| Board fan control | Current kernel path unavailable; bounded driver integration implemented | The forced probe exposed `pwm1`–`pwm8` as read-only attributes and no `pwm*_enable` or `fan_control_watchdog`. Linux XTU can request a confirmed 60-second full-speed test and automatic restoration only when a driver exposes those standard controls plus its restore watchdog. The external driver's ASRock curve mapping is a candidate but has not been loaded or validated on this board. |
| Intel SMBus/I²C adapter enumeration | Supported and tested (read-only) | Intel SMBus `i2c-2` and DesignWare `i2c-0/1` are present. Adapter presence does not establish SPD access. |
| Intel PMT | Untested | No PMT endpoint was identified in the collected host inventory. |
| BIOS profile automation | Unsupported | No supported ASRock Linux firmware configuration API was found. |

## Write gate

Preflight now requires a full CPU model, board model and BIOS version tuple in the validated hardware list before enabling privileged writes. A family/model match continues to permit read-only telemetry. This is intentionally stricter than the generic Arrow Lake-S platform match.
