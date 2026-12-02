---
id: TASK-3183
title: Disable unused I2C on custom ESP32 OpenTherm hardware
status: In Review
assignee:
  - '@codex'
created_date: '2026-12-02T08:36:01Z'
updated_date: '2026-12-02T09:21:03Z'
labels: []
dependencies: []
ordinal: 1213000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
User confirmed no I2C devices. Their OT GPIOs 18/21/22/23 conflict with current I2C 21/22. Disable I2C initialization and OTA watchdog writes on both custom targets, preserve user pin edits and leave supported S3 hardware unchanged.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Real startup I2C call paths are inactive for custom target and preserved for existing boards
- [x] #2 OTA skips the external I2C watchdog when capability is absent
- [x] #3 Host regressions fail on old code and pass fix; custom 8MB build and quick evaluator pass
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
User confirmed no I2C devices. Added HAS_I2C=0 and SDA/SCL=-1 on both custom targets; guarded early setup, primary watchdog I2C begin, OLED probe and OTA watchdog write. Internal task watchdog retained. User OT pins 18/21/22/23 unchanged. Real-code host harness: old custom path 7 Wire calls, fixed 0; existing OTGW32 path preserved. Focused 34 tests pass and evaluator zero FAIL. Full esp32-custom-8mb build passed, app 1870560 B, RTC check passed, filesystem and merged images generated (build/logs/build-20261202-094102.log). Docs updated. Hardware validation pending; no flashing or publication.

User requested separate commits for I2C/pin changes and serial monitor configuration. First commit includes the current user OT pin mapping with the I2C conflict fix, regression test and related documentation. Required firmware prerelease bump beta.506 to beta.507; existing successful binary remains beta.506 and this version-only bump is not rebuilt or bench-tested. Task remains In Review for hardware validation.
<!-- SECTION:NOTES:END -->
