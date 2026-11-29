---
id: "ADR-312"
title: "Experimental original ESP32 custom build (amends ADR-128)"
status: "Proposed"
date: "2026-11-29"
binding: false
gate: null
documents_shipped: false
verified_in: []
supersedes: []
superseded_by: null
---

# ADR-312: Experimental original ESP32 custom build (amends ADR-128)

## Status

Proposed. Guideline-level under ADR-080. TASK-3177 is a user-requested local
experiment; it does not add a supported public release platform to ADR-128.

## Context

The user's existing custom hardware uses an original ESP32 and two OpenTherm
interfaces. Its schematic is currently unavailable. The present build targets,
updater, and distribution tools assume ESP32-S3 silicon.

## Decision

Add an explicit `esp32-custom` PlatformIO target with provisional 4 MB flash,
no enabled pseudo-static RAM (PSRAM), and a separately compiled original-ESP32
safeboot updater. Reuse the current Arduino framework and OTDirect engines.
Exclude the experiment from the default and `all` release builds. Disable
unconfirmed peripherals and the S3-specific flash-script zip for this target.
Exclude optional Bluetooth Low Energy (BLE) sensor support from this initial
port after the pinned NimBLE configuration failed on the original ESP32.
Use the existing per-board capacity constants to retain 128 cycle records,
512 intraday heating-curve samples, 64 flow samples and 64 tail samples. The
first link overflowed static DRAM by 8,648 bytes; reducing these capacities
allows linking without changing the SAT algorithms or the S3 capacities.
Keep every existing supported target unchanged.

## Alternatives Considered

- Replace the hardware: unavailable under the user's constraints.
- Change the shared S3 target: risks existing supported hardware and packaging.
- Migrate to a different build system: unnecessary for this hardware experiment.

## Consequences

The user can compile the port before recovering the schematic. A successful
build establishes compilation only. Pin assignments, electrical compatibility,
memory headroom, boot behavior and two-sided OpenTherm timing require hardware
validation before use. Public platform support remains a maintainer decision.

The benefit is isolated original-ESP32 compilation without changing release
defaults. The cost is an additional experimental build configuration and updater
to maintain; it has no hardware validation yet.

## Related Decisions

- ADR-128: the supported 2.x release line remains ESP32-S3 only.
- ADR-191: reuse the 4 MB partition layout and separate safeboot updater.
- ADR-239: keep the RTC guard and check the resulting linked memory layout.

## References

- `platformio.ini`, `safeboot/platformio.ini`, and `build.py`: existing build paths.
- `src/libraries/Platform/src/boards.h`: board capabilities and GPIO maps.
- `docs/guides/CUSTOM_ESP32.md`: provisional wiring and verification procedure.

## Verification

`tests/test_build_custom_esp32.py` checks chip selection, bootloader placement,
unchanged default selection and refusal to mix updater images across chips or
use a stale custom updater. Run the wrapper for firmware and filesystem checks.
It also verifies that the custom merge skips S3 migration slices and that S3
flash helpers are not copied into the custom output. Existing BLE discovery
payload tests cover the shared MQTT JSON helper moved outside the BLE guard.
