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
| Motherboard/VRM sensors | Unsupported on this boot | The board manual identifies an NCT6686D. After the user loaded the in-tree `nct6683` module, the kernel log recognized the chip at `0x2e:0xa20`, but its platform device had no bound driver and no NCT hwmon device appeared. |
| Board fan speeds | Unsupported in this session; chip driver available but unbound | The board manual identifies eight fan headers connected to the NCT6686D. The module load exposed no fan RPM attributes or header mapping. |
| Board fan control | Experimental / untested on this board | Kernel documentation lists fan write support on selected boards, including an ASRock B850 Steel Legend WiFi, but not the Z890 Pro RS. No PWM controls were exposed and no control writes were attempted. The module's `force` option for unknown vendors was not used. |
| Intel SMBus/I²C adapter enumeration | Supported and tested (read-only) | Intel SMBus `i2c-2` and DesignWare `i2c-0/1` are present. Adapter presence does not establish SPD access. |
| Intel PMT | Untested | No PMT endpoint was identified in the collected host inventory. |
| BIOS profile automation | Unsupported | No supported ASRock Linux firmware configuration API was found. |

## Write gate

Preflight now requires a full CPU model, board model and BIOS version tuple in the validated hardware list before enabling privileged writes. A family/model match continues to permit read-only telemetry. This is intentionally stricter than the generic Arrow Lake-S platform match.
