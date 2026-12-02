---
id: "ADR-313"
title: "Experimental 8MB original ESP32 A/B OTA target (amends ADR-312)"
status: "Proposed"
date: "2026-11-29"
binding: false
gate: null
documents_shipped: false
verified_in: []
supersedes: []
superseded_by: null
---

# ADR-313: Experimental 8MB original ESP32 A/B OTA target (amends ADR-312)

## Status

Proposed. Guideline-level under ADR-080. TASK-3186 implements the user's
requested local experiment; public supported platforms remain unchanged.

## Context

The user expects an 8 MB original ESP32 module and requested A/B over-the-air
(OTA) updates. `hasSpareAppOtaSlot()` and the upload handler already support
writing an inactive OTA app slot, but all configured targets had one slot.
`scripts/ota_flash.py` unconditionally entered the recovery updater, and build
metadata assumed one shared partition CSV file.

## Decision

Add the opt-in `esp32-custom-8mb` target and
`partitions_otgw_esp32_8mb_ab.csv`. Preserve the recovery updater, app0 and
filesystem addresses from the 4 MB layout; place an equal 2240 KiB app1 slot at
`0x400000`. Identify this layout as `ab8m` in firmware and update preflight.
Select the partition CSV and separately named 8 MB recovery image by target.

Use the existing direct OTA upload handler and bootloader rollback. Delay
startup confirmation when either a recovery app or a second OTA slot exists.
Keep the one-slot OTA-metadata cleanup and confirmation-copy operations gated
to one OTA slot. Route the CLI directly when `app_ota_available` is true. The
existing manual web upload supports this path; retain the one-action page's
explicit instruction to use the manual form on a direct-OTA device.

## Alternatives Considered

- Replace the 4 MB configuration: rejected because the module capacity is
  unconfirmed and the existing target remains useful.
- Remove safeboot and maximize both app slots: rejected because both current
  app images fit and retaining the independent recovery updater is useful.
- Implement a new updater: rejected because the existing Arduino Update path
  selects the inactive slot and the pinned bootloader supports rollback.

## Consequences

Positive: A/B app updates can retain the previous firmware, while preserving
the existing recovery and filesystem geometry. No default or release target
changes. Negative: another experimental target and recovery image require
maintenance; unused upper flash remains and LittleFS/settings have no A/B copy.
An initial USB layout installation and hardware validation are required.

## Related Decisions

- ADR-312: original ESP32 experiment and its unverified hardware mapping.
- ADR-191: independent recovery updater and 4 MB layout.
- ADR-298: explicit partition-layout identity and update preflight.
- ADR-239: preserve and check the RTC slow-memory guard.

## References

- `src/OTGW-firmware/OTGW-ModUpdateServer-esp32.h`: inactive-slot upload,
  layout reporting, single-slot metadata guards and app confirmation.
- `src/OTGW-firmware/OTGW-firmware.ino`: delayed rollback confirmation hook.
- `docs/guides/CUSTOM_ESP32.md`: installation and validation procedure.

## Verification

`tests/test_ota_ab_8mb.py` checks geometry, updater isolation, CLI direct routing
and preservation of A/B metadata. `tests/test_firmware_ota_path.py` compiles the
real partition-selection helpers with A or B running. Existing updater tests
cover the single-slot path. Build the app, recovery updater and filesystem via
the repository wrapper and inspect merged images. A/B switching and rollback
on physical hardware remain separate bench checks.
