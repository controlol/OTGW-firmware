"""8MB custom target geometry and direct OTA client routing."""
import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import build

spec = importlib.util.spec_from_file_location("ota_ab_client", ROOT / "scripts/ota_flash.py")
ota = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ota)


class Ab8mbTests(unittest.TestCase):
    def test_geometry_has_two_equal_nonoverlapping_slots_within_8mb(self):
        cfg = build.TARGETS["esp32-custom-8mb"]
        self.assertEqual(cfg["flash_size"], "8MB")
        table = build.read_partition_table(ROOT, "esp32-custom-8mb")
        self.assertEqual(table["app0"], (0x100000, 0x230000))
        self.assertEqual(table["app1"], (0x400000, 0x230000))
        self.assertEqual(table["spiffs"], (0x330000, 0xC0000))
        spans = sorted(table.values())
        for (start, size), (next_start, _) in zip(spans, spans[1:]):
            self.assertLessEqual(start + size, next_start)
        self.assertLessEqual(spans[-1][0] + spans[-1][1], 8 * 1024 * 1024)
        self.assertNotIn("app1", build.read_partition_table(ROOT))

    def test_8mb_cannot_use_4mb_updater(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "build").mkdir()
            (root / "build/OTGW-safeboot-custom-0.0.0.bin").write_bytes(b"4mb")
            self.assertIsNone(build.find_safeboot_bin(root, "0.0.0", "esp32-custom-8mb"))

    def test_direct_client_does_not_reboot_into_recovery(self):
        with tempfile.TemporaryDirectory() as tmp:
            app = Path(tmp) / "app.ino.bin"
            app.write_bytes(b"app")
            device = {"device": {"firmware_ota": "direct", "app_ota_available": True}}
            with mock.patch.object(ota, "_get_json", return_value=device), \
                 mock.patch.object(ota, "_post") as post, \
                 mock.patch.object(ota, "_wait", return_value="new-version"), \
                 mock.patch.object(ota.time, "sleep"), \
                 mock.patch.object(ota.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, "HTTP 200", "")):
                ota.flash_app("unit", "", str(app))
                post.assert_not_called()

    def test_layout_marker_is_understood_by_cli(self):
        self.assertEqual(ota.FS_PARTITION_BY_LAYOUT["ab8m"], 0xC0000)

    def test_ab_keeps_previous_slot_metadata(self):
        source = (ROOT / "src/OTGW-firmware/OTGW-ModUpdateServer-esp32.h").read_text()
        for name in ("safebootDropStaleOtadata", "safebootWriteValidCopy"):
            body = source.split("inline void " + name + "(", 1)[1].split("\n}", 1)[0]
            self.assertIn("esp_ota_get_app_partition_count() != 1) return;", body)
            self.assertLess(body.index("esp_ota_get_app_partition_count()"), body.index("esp_partition_erase_range"))


if __name__ == "__main__":
    unittest.main()
