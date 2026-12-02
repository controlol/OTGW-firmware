---
id: TASK-3184
title: Configure custom ESP32 serial monitor for COM7 at 115200 baud
status: In Review
assignee:
  - '@codex'
created_date: '2026-12-02T09:17:56Z'
updated_date: '2026-12-02T09:23:42Z'
labels: []
dependencies: []
ordinal: 1214000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
User flashed the custom ESP32 using COM7 and reports wrong serial monitor baud/port. Override monitor settings for custom targets only; retain PIC and existing board settings. Do not open or flash hardware.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Both custom environments resolve monitor_port COM7 and monitor_speed 115200
- [x] #2 Existing shared monitor default remains unchanged and instructions explain reopening the monitor
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Configured monitor_speed=115200 and monitor_port=COM7 in env:esp32-custom, inherited by esp32-custom-8mb. PlatformIO project config --json-output verifies both resolved environments and unchanged shared 9600 default; evidence .cache/custom-monitor-config.json. SDK console and safeboot both use 115200. Documentation explains closing/reopening monitor, optional port reassignment and telnet logging. No hardware connection, firmware rebuild or reflash performed.

User requested a separate commit for monitor configuration. This commit contains only COM7/115200 settings and matching documentation/project notes; no firmware source or version bump. Both custom environments were verified through PlatformIO resolved config; no device opened.
<!-- SECTION:NOTES:END -->
