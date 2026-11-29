# Experimental original ESP32 OTDirect build

TASK-3177 prepares a custom board with both a thermostat-facing OpenTherm
slave and a boiler-facing OpenTherm master. This is an experimental local port;
the supported S3 release targets and default build are unchanged.

## Build

From PowerShell in the repository root:

```powershell
.\build.bat --target esp32-custom --no-zip
```

On Linux/macOS use `./build.sh --target esp32-custom --no-zip`.
PlatformIO installs the pinned pioarduino 55.03.35 / Arduino-ESP32 3.3.5 toolchain.
No separate ESP-IDF installation is needed. The VS Code extension is optional.
Select the `esp32-custom` environment in PlatformIO when inspecting this port;
the repository default remains the existing S3 environment.

Artifacts in `build/` use the `esp32-custom` name. The original ESP32 bootloader
belongs at 0x1000; merged images include padding from address zero. Its separately
built updater is named `OTGW-safeboot-custom-<version>.bin`. S3 updater images
must never be used with this target. The existing flash-script distribution zip
is disabled because those tools assume an S3. No flashing is part of preparation.

## Hardware assumptions to verify before flashing

| Item | Provisional configuration |
| --- | --- |
| Module | Original ESP32, generic `esp32dev` |
| Flash | 4 MB, DIO, 40 MHz |
| PSRAM | Disabled; capacity unknown |
| Boiler RX / TX | GPIO32 / GPIO33, **unverified** |
| Thermostat RX / TX | GPIO16 / GPIO17, **unverified** |
| PIC | Absent |
| BLE sensors, Ethernet, OLED, LEDs, bypass relay, switched step-up | Disabled |
| I2C | GPIO21 / GPIO22; no device assumed |
| BOOT button | GPIO0 |

The remembered GPIO pairs do not establish which pair belongs to which interface
or its RX/TX order. Check all four against the schematic and change the custom
block in `src/libraries/Platform/src/boards.h`. GPIO16/17 may be occupied by PSRAM
on some modules; confirm the module marking. Also verify interface polarity,
power supply, electrical levels, boot pins, and any required enable signals.
The existing optional Dallas/output settings must be reviewed before enabling
them on this custom board. Do not connect the boiler or thermostat for a first
boot with the provisional mapping.

The target retains the existing OTDirect gateway behavior. Confirm gateway mode
in settings when testing both interfaces; no hardware timing or forwarding result
can be inferred from successful compilation.

BLE sensor support is excluded from this initial port: the pinned NimBLE
configuration fails on original ESP32 with an undefined
`CONFIG_BT_NIMBLE_MSYS_2_BLOCK_SIZE`. Wi-Fi and both OpenTherm interfaces remain
enabled. The existing S3 BLE configuration is unchanged.

The original ESP32 static-DRAM limit also requires smaller existing SAT buffers:
128 cycle-window records, 512 intraday heating-curve samples, 64 flow samples,
and 64 tail samples. SAT's algorithms are unchanged, but the history may retain
fewer samples than an S3 and needs validation if you intend to enable SAT.
