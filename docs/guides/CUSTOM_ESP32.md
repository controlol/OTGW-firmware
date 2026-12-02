# Experimental original ESP32 OTDirect build

TASK-3185 prepares a custom board with both a thermostat-facing OpenTherm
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

The custom targets' PlatformIO serial monitor uses COM7 at 115200 baud. Select
the custom environment, close any running monitor and reopen it after changing
these settings. Change `monitor_port` in `[env:esp32-custom]` if Windows assigns
a different port. No firmware rebuild or reflash is needed for monitor settings.
Normal application debug output goes to telnet; the serial monitor shows the
ESP32 boot console and the safeboot updater's serial messages.

Artifacts in `build/` use the `esp32-custom` name. The original ESP32 bootloader
belongs at 0x1000; merged images include padding from address zero. Its separately
built updater is named `OTGW-safeboot-custom-<version>.bin`. S3 updater images
must never be used with this target. The existing flash-script distribution zip
is disabled because those tools assume an S3. No flashing is part of preparation.

## 8 MB variant with A/B firmware OTA

TASK-3186 adds a separate target for a confirmed 8 MB module:

```powershell
.\build.bat --target esp32-custom-8mb --no-zip --no-archive
```

Use `./build.sh` with the same arguments on Linux/macOS. The PlatformIO
environment is `esp32-custom-8mb`; the existing 4 MB target is unchanged.
PSRAM remains disabled and the same provisional IO map and RAM profile apply.

| Partition | Offset | Size | Purpose |
| --- | --- | --- | --- |
| safeboot | `0x10000` | 960 KiB | Recovery updater |
| app0 / ota_0 | `0x100000` | 2240 KiB | App slot A |
| LittleFS | `0x330000` | 768 KiB | Shared web files and settings |
| coredump | `0x3F0000` | 64 KiB | Crash capture |
| app1 / ota_1 | `0x400000` | 2240 KiB | App slot B |

Install the new partition layout once over USB using this target's
`*-merged-full.bin`. It contains the bootloader, partition table, recovery
updater, slot A and filesystem; no slot B image is packaged, so the factory image does
not need to be 8 MB long. Do not use the existing S3 flash helper scripts.
The 8 MB recovery image has its own `OTGW-safeboot-ab8m-<version>.bin` name.

After boot, `/api/v2/device/info` should report `partition_layout: "ab8m"`,
`firmware_ota: "direct"` and `app_ota_available: true`. In `/update`, use the
manual firmware form to send this target's plain `.ino.bin`; the one-action
safeboot flow is deliberately unavailable for a direct-OTA device. The CLI
also supports direct A/B uploads when explicit image paths are supplied:

```powershell
python scripts/ota_flash.py --host <device-ip> --app <8mb-image.ino.bin> --fs <matching.littlefs.bin>
```

The running app writes the inactive slot, then reboots into it. Startup
confirmation is delayed until the existing 30-second loop health gate (or a
planned restart). A crash/reset before confirmation allows the bootloader to
return to the previous valid app. If no valid OTA app remains, safeboot is the
recovery route. The metadata repair used by the single-slot layout is skipped
on A/B, preserving the previous slot's record.

A/B protects firmware images. LittleFS and settings are shared; they have no
second rollback copy. The CLI waits for startup confirmation before updating
the filesystem. Verify A-to-B, B-to-A, interrupted upload and failed-start
rollback on hardware before relying on recovery. Changing the partition table
still requires USB; OTA uploads accept app images, not factory images.

## Hardware assumptions to verify before flashing

| Item | Provisional configuration |
| --- | --- |
| Module | Original ESP32, generic `esp32dev` |
| Flash | 4 MB, DIO, 40 MHz |
| PSRAM | Disabled; capacity unknown |
| Boiler RX / TX (`PIN_OT_MASTER_IN` / `_OUT`) | GPIO22 / GPIO23, RX with internal pull-up |
| Thermostat RX / TX (`PIN_OT_SLAVE_IN` / `_OUT`) | GPIO18 / GPIO21, RX with internal pull-down |
| PIC | Absent |
| BLE sensors, Ethernet, OLED, LEDs, bypass relay, switched step-up | Disabled |
| I2C | Disabled (`HAS_I2C=0`); SDA/SCL are unused (`-1`) |
| BOOT button | GPIO0 |

OTGW names each OpenTherm line after the role the gateway plays on it: `MASTER`
means the gateway is master, so `PIN_OT_MASTER_*` is the boiler side. The
board's original firmware names each line after the device at the far end, so
its "master" pins are the thermostat side. Copying those names one to one into
`PIN_OT_MASTER_*` puts the boiler protocol on the thermostat hardware and the
reverse, and neither side then communicates.

The board's receive stages also need the ESP32's internal pulls, which its
original firmware enables: pull-up on the boiler RX and pull-down on the
thermostat RX. `OpenTherm::begin()` sets a plain input, so OTDirect re-applies
the pulls after each start (`OT_MASTER_IN_PULL` / `OT_SLAVE_IN_PULL` in
`boards.h`). With both TX lines idle the boiler RX reads LOW, so the boot bus
probe checks for LOW on this board (`OT_MASTER_IN_IDLE_LEVEL`).

The thermostat RX reads HIGH while the line idles, the opposite of what the
OpenTherm library assumes for a slave input. The library learns the inverted
idle level from the first frame, so expect one invalid thermostat frame after
boot. The library forgets the learned level after 1.25 s without thermostat
traffic, so a thermostat that pauses longer costs one frame each time.

The pin map has not yet been validated on a live bus. GPIO16/17 may be occupied by PSRAM
on some modules; confirm the module marking. Also verify interface polarity,
power supply, electrical levels, boot pins, and any required enable signals.
The existing optional Dallas/output settings must be reviewed before enabling
them on this custom board. Do not connect the boiler or thermostat for a first
boot with the provisional mapping.

I2C startup, OLED probing and the I2C watchdog write during OTA are disabled on
both custom targets. GPIO21/22 can therefore be used by the OpenTherm interfaces.
Setting SDA/SCL to `-1` alone is not sufficient: the ESP32 core can substitute
default I2C pins, so the capability flag also prevents the bus calls entirely.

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

Task IDs were renumbered to avoid collisions with upstream: the custom ESP32
build is TASK-3185 (formerly TASK-3177), and the 8 MB A/B configuration is
TASK-3186 (formerly TASK-3178). Historical commits and source comments retain
the original IDs.
