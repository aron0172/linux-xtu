# Hardware discovery report

Generated: 2026-12-30T15:21:08.794593+00:00

## System

- Kernel: `7.0.0-48-generic`
- CPU: Intel(R) Core(TM) Ultra 7 270K Plus
- Board: ASRock Z890 Pro RS
- BIOS: 3.40 (09/15/2026)
- MSR device: present=True, readable=False
- I²C adapters exposed: 24
- hwmon devices exposed: 6

## DIMM details

# dmidecode 3.6
Scanning /dev/mem for entry point.
/sys/firmware/dmi/tables/smbios_entry_point: Permission denied
Can't read memory from /dev/mem

## Linux XTU capability preflight

- Mode: `read-only`
- Write compatibility: `Intel(R) Core(TM) Ultra 7 270K Plus / Z890 Pro RS / BIOS 3.40 is not in the exact write-validated hardware list; telemetry remains available`
- DDR5 live telemetry: `short read of the host bridge config space`

## PCI devices

00:00.0 Host bridge [0600]: Intel Corporation Core Ultra 200S/200S-Plus Series Processors with 8 P-Cores 16 E-Cores Host Bridge [8086:7d1a] (rev 01)
00:01.0 PCI bridge [0604]: Intel Corporation Meteor Lake-H PCIe Root Port #12 [8086:7ecc] (rev 10)
00:02.0 VGA compatible controller [0300]: Intel Corporation Arrow Lake-S [Intel Graphics] [8086:7d67] (rev 06)
00:04.0 Signal processing controller [1180]: Intel Corporation Core Ultra 200 Series Processors Dynamic Tuning Technology (DTT) [8086:ad03] (rev 01)
00:06.0 PCI bridge [0604]: Intel Corporation Arrow Lake-HX PCIe Root Port #13 [8086:ae4d] (rev 10)
00:07.0 PCI bridge [0604]: Intel Corporation Meteor Lake-P Thunderbolt 4 PCI Express Root Port #0 [8086:7ec4] (rev 10)
00:07.1 PCI bridge [0604]: Intel Corporation Meteor Lake-P Thunderbolt 4 PCI Express Root Port #1 [8086:7ec5] (rev 10)
00:08.0 System peripheral [0880]: Intel Corporation Arrow Lake-HX Gauss Newton Algorithm (GNA) [8086:ae4c] (rev 10)
00:0b.0 Processing accelerators [1200]: Intel Corporation Arrow Lake NPU [8086:ad1d] (rev 01)
00:0d.0 USB controller [0c03]: Intel Corporation Meteor Lake-P Thunderbolt 4 USB Controller [8086:7ec0] (rev 10)
00:0d.2 USB controller [0c03]: Intel Corporation Meteor Lake-P Thunderbolt 4 NHI #0 [8086:7ec2] (rev 10)
00:14.0 RAM memory [0500]: Intel Corporation Arrow Lake-HX Shared SRAM (SOC-S) [8086:ae7f] (rev 10)
00:1f.0 ISA bridge [0601]: Intel Corporation Device [8086:ae0d] (rev 10)
00:1f.5 Serial bus controller [0c80]: Intel Corporation Arrow Lake-HX SPI (flash) Controller [8086:ae23] (rev 10)
01:00.0 Non-Volatile memory controller [0108]: Kingston Technology Company, Inc. NV3 NVMe SSD [SM2268XT2] (DRAM-less) [2646:5028] (rev 03)
02:00.0 PCI bridge [0604]: Advanced Micro Devices, Inc. [AMD/ATI] Navi 10 XL Upstream Port of PCI Express Switch [1002:1478] (rev 10)
03:00.0 PCI bridge [0604]: Advanced Micro Devices, Inc. [AMD/ATI] Navi 10 XL Downstream Port of PCI Express Switch [1002:1479] (rev 10)
04:00.0 VGA compatible controller [0300]: Advanced Micro Devices, Inc. [AMD/ATI] Navi 31 [Radeon RX 7900 XT/7900 XTX/7900 GRE/7900M] [1002:744c] (rev c8)
04:00.1 Audio device [0403]: Advanced Micro Devices, Inc. [AMD/ATI] Navi 31 HDMI/DP Audio [1002:ab30]
80:14.0 USB controller [0c03]: Intel Corporation 800 Series PCH USB 3.1 xHCI HC [8086:7f6e] (rev 10)
80:14.5 Non-VGA unclassified device [0000]: Intel Corporation Device [8086:7f2f] (rev 10)
80:15.0 Serial bus controller [0c80]: Intel Corporation 800 Series PCH I2C Controller #0 [8086:7f4c] (rev 10)
80:15.2 Serial bus controller [0c80]: Intel Corporation 800 Series Chipset Family I2C [8086:7f4e] (rev 10)
80:16.0 Communication controller [0780]: Intel Corporation 800 Series PCH HECI #1 [8086:7f68] (rev 10)
80:17.0 SATA controller [0106]: Intel Corporation 800 Series Chipset Family SATA Controller (AHCI) [8086:7f62] (rev 10)
80:1b.0 PCI bridge [0604]: Intel Corporation 800 Series PCH PCIe Root Port #17 [8086:7f40] (rev 10)
80:1c.0 PCI bridge [0604]: Intel Corporation 800 Series Chipset Family PCIe Root Port [8086:7f3a] (rev 10)
80:1f.0 ISA bridge [0601]: Intel Corporation Z890 Chipset LPC/eSPI Controller [8086:7f04] (rev 10)
80:1f.3 Audio device [0403]: Intel Corporation 800 Series ACE (Audio Context Engine) [8086:7f50] (rev 10)
80:1f.4 SMBus [0c05]: Intel Corporation 800 Series PCH SMBus Controller [8086:7f23] (rev 10)
80:1f.5 Serial bus controller [0c80]: Intel Corporation 800 Series PCH SPI (flash) Controller [8086:7f24] (rev 10)
81:00.0 Non-Volatile memory controller [0108]: Solid State Storage Technology Corporation CL4-8D512 NVMe SSD M.2 (DRAM-less) [1e95:1007] (rev 03)
82:00.0 Ethernet controller [0200]: Realtek Semiconductor Co., Ltd. RTL8125 2.5GbE Controller [10ec:8125] (rev 05)

## Safety

Read-only collection. No I2C probing, register writes, firmware changes, or module loading.
