---
id: TASK-3186
title: Add 8MB original ESP32 A/B OTA build configuration
status: In Review
assignee:
  - '@codex'
created_date: '2026-12-02T13:24:27Z'
updated_date: '2026-12-02T13:24:49Z'
labels: []
dependencies: []
ordinal: 1212000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Add an opt-in 8MB original ESP32 OTDirect target with two full OTA app slots and retain recovery updater. Reuse direct upload and rollback logic; adapt partition metadata, packaging, UI and CLI routing. Preserve existing targets; no flashing.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Separate 8MB target builds app filesystem recovery updater and correct merged image
- [x] #2 Direct OTA routing and rollback metadata support either app slot with regression evidence
- [x] #3 Documentation covers USB layout installation provisional wiring and hardware validation
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Added esp32-custom-8mb with 8MB headers, ab8m layout, retained 960KiB safeboot, 2240KiB app A at 0x100000 and B at 0x400000, shared 768KiB LittleFS. Target-aware CSV and isolated recovery image; defaults and 4MB config unchanged. CLI now uses direct inactive-slot upload when reported available. Startup confirmation deferred for A/B; one-slot otadata repair remains disabled with two slots. Full wrapper SUCCESS: build/logs/build-20261129-201753.log. Verified all 7 binary partition entries, 8MB ESP32 app/bootloader/updater headers, ab8m marker and all 5 merged payloads (.cache/ab8m-artifact-check.json). Final host tests: 95 passed / 2 skipped; evaluator zero FAIL. Old startup hook repro fails and fixed hook passes. Documentation and proposed ADR-313 added. In Review pending actual flash capacity, schematic pins, A-to-B/B-to-A and failed-start/power-loss validation; nothing flashed or published.

User approved committing the existing 8MB A/B implementation on feature/support-esp32. Required prerelease bump advances beta.505 to beta.506 with synchronized banners. Implementation validation remains 95 tests passed / 2 skipped, evaluator zero FAIL, and successful 8MB build with verified headers/partitions/merged payloads. The previously built artifacts are beta.505; beta.506 has not been rebuilt or bench-tested. Hardware validation remains pending and task stays In Review.

Renumbered from TASK-3178 on 2026-12-02 at the user's request to resolve the origin/dev ID collision. Original creation: 2026-11-29T19:12:42Z; original update: 2026-11-29T19:31:36Z. No implementation or validation status changed.
<!-- SECTION:NOTES:END -->
