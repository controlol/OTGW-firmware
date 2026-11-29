"""Keep the experimental original ESP32's updater separate from S3 images."""
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build


class CustomEsp32BuildTests(unittest.TestCase):
    def test_repeat_build_replaces_previous_generated_artifacts(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out = root / "build"
            out.mkdir()
            for suffix in ("ino.bin", "littlefs.bin", "elf"):
                (out / f"OTGW-firmware-esp32-custom.{suffix}").write_bytes(b"new")
                (out / f"OTGW-firmware-esp32-custom-0.0.0.{suffix}").write_bytes(b"old")
            with mock.patch.object(build.config, "BUILD_DIR", out):
                build.rename_build_artifacts(root, "0.0.0", "esp32-custom")
            for suffix in ("ino.bin", "littlefs.bin", "elf"):
                self.assertEqual((out / f"OTGW-firmware-esp32-custom-0.0.0.{suffix}").read_bytes(), b"new")

    def test_custom_target_does_not_copy_s3_flash_helpers(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "build").mkdir()
            (root / "flash_otgw.bat").write_text("S3 helper")
            build.copy_flash_scripts(root, target="esp32-custom")
            self.assertFalse((root / "build/flash_otgw.bat").exists())

    def test_custom_merge_does_not_make_s3_migration_slices(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out = root / "build"
            out.mkdir()
            for name in ("OTGW-firmware-esp32-custom-0.0.0.ino.bin",
                         "OTGW-firmware-esp32-custom-0.0.0.littlefs.bin",
                         "esp32-custom-bootloader.bin", "esp32-custom-partitions.bin",
                         "OTGW-safeboot-custom-0.0.0.bin"):
                (out / name).write_bytes(b"safeboot")
            core = root / ".platformio/packages/core"
            core.mkdir(parents=True)
            (core / "boot_app0.bin").write_bytes(b"otadata")

            def merge(cmd, **kwargs):
                self.assertIn("0x1000", cmd)
                Path(cmd[cmd.index("-o") + 1]).write_bytes(b"merged")

            with mock.patch.object(build, "run_command", side_effect=merge), \
                 mock.patch.object(build, "read_partition_table", return_value={"safeboot": (0x10000, 0xF0000)}), \
                 mock.patch.object(build, "write_migration_slices") as migrate:
                self.assertIsNotNone(build.create_merged_binary(root, "0.0.0", "esp32-custom"))
                migrate.assert_not_called()

    def test_original_chip_and_bootloader_address(self):
        target = build.TARGETS["esp32-custom"]
        self.assertEqual(target["chip"], "esp32")
        self.assertEqual(target["bootloader_offset"], "0x1000")
        self.assertEqual(build.build_arg_parser().parse_args([]).target, "esp32-combo")
        self.assertEqual(build.build_arg_parser().parse_args(
            ["--target", "esp32-custom"]).target, "esp32-custom")

    def test_updaters_cannot_cross_chip_boundaries(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "build").mkdir()
            custom = root / "build/OTGW-safeboot-custom-0.0.0.bin"
            custom.write_bytes(b"custom")
            self.assertIsNone(build.find_safeboot_bin(root, "0.0.0", "esp32"))
            self.assertEqual(build.find_safeboot_bin(root, "0.0.0", "esp32-custom"), custom)
            custom.unlink()
            (root / "build/OTGW-safeboot-0.0.0.bin").write_bytes(b"s3")
            self.assertIsNone(build.find_safeboot_bin(root, "0.0.0", "esp32-custom"))

    def test_custom_updater_must_match_build_version(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "build").mkdir()
            (root / "build/OTGW-safeboot-custom-old.bin").write_bytes(b"stale")
            self.assertIsNone(build.find_safeboot_bin(root, "new", "esp32-custom"))


if __name__ == "__main__":
    unittest.main()
