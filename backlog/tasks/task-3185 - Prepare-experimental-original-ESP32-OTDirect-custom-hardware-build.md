---
id: TASK-3185
title: Prepare experimental original ESP32 OTDirect custom hardware build
status: In Review
assignee:
  - '@codex'
created_date: '2026-12-02T13:24:02Z'
updated_date: '2026-12-02T13:24:19Z'
labels: []
dependencies: []
ordinal: 1211000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
User is constrained to original ESP32, provisionally 4MB flash and no PSRAM; needs thermostat slave and boiler master. GPIO pairs 16/17 and 32/33 unverified. Separate compile target, preserve S3 defaults, no flashing.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Separate original ESP32 target and chip-correct artifacts configured
- [x] #2 Firmware and filesystem build verified or concrete dependency blockers recorded
- [x] #3 Provisional pin and hardware assumptions documented
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Target esp32-custom added for two-sided OTDirect, provisional 4MB and no PSRAM; unverified GPIO mapping documented. Dedicated original-chip safeboot image and no S3 flash-script zip. Targeted build and pin checks pass; evaluator has zero FAIL. Build environment required a regular Python 3.11 venv after embedded Python import failures. Hardware remains untested.

Firmware and filesystem compiled for original ESP32 with 4MB flash and no PSRAM. BLE excluded; no-BLE stubs and common MQTT JSON helper fixed. Original link overflowed static DRAM by 8648 bytes; custom per-board history capacities now 128 cycle records, 512 intraday, 64 flow and 64 tail. S3 defaults unchanged. Final packaging checks reproduce S3 migration/helper bugs red and pass after fix. 48 targeted tests passed, 2 skipped; evaluator zero FAIL. Hardware not flashed.

Final evidence: build/logs/build-20261129-190513.log full wrapper SUCCESS, app 1872272 bytes, filesystem 786432 bytes, updater 949008 bytes, merged-full 4128768 bytes. Header checks confirm original ESP32 chip ID 0, 4MB DIO 40MHz; RTC guard check passed. All five merged payload offsets verified. Final host tests 49 passed / 2 skipped; evaluator zero FAIL. Windows repeat-build rename regression red then green with Path.replace. Ledger OTGW-field-data/_builds/esp32-custom-20261129-190513.md. In Review: schematic/pins, actual flash/PSRAM and hardware behavior still unverified; no flashing or publication performed.

User requested committing existing work on feature/support-esp32. Required bin/bump-prerelease.sh advanced beta.504 to beta.505 with synchronized source banners. Pre-commit verification: 49 host tests passed, 2 skipped; evaluator zero FAIL (.cache/esp32-custom-commit-tests.log and .cache/esp32-custom-commit-evaluate.log). Previous successful hardware-free binary remains beta.504; the version bump has not been rebuilt or bench-tested. Task remains In Review for hardware verification.

Renumbered from TASK-3177 on 2026-12-02 at the user's request to resolve the origin/dev ID collision. Original creation: 2026-11-29T17:35:04Z; original update: 2026-11-29T19:08:44Z. No implementation or validation status changed.
<!-- SECTION:NOTES:END -->
