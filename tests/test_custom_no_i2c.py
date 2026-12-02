"""Compile the real custom-board startup, watchdog, OLED and OTA I2C paths."""
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from test_sat_pwm_override import compile_cpp


def function(source, signature):
    start = source.index(signature)
    brace = source.index("{", start)
    depth = 1
    end = brace + 1
    while depth:
        depth += (source[end] == "{") - (source[end] == "}")
        end += 1
    return source[start:end]


class CustomNoI2c(unittest.TestCase):
    def run_board(self, board):
        src = ROOT / "src/OTGW-firmware"
        ino = (src / "OTGW-firmware.ino").read_text(encoding="utf-8")
        boot = ino[ino.index("  // I2C must be on the board's pins"):ino.index("  WatchDogEnabled(0);")]
        core = (src / "OTGW-Core.ino").read_text(encoding="utf-8")
        core = core[core.index("#else  // !HAS_PIC_WATCHDOG"):]
        wd = function(core, "void initWatchDog(")
        # The host helper uses C++17; preserve the initializer values/order.
        wd = re.sub(r"\.(timeout_ms|idle_core_mask|trigger_panic)\s*=\s*", "", wd)
        oled = function((src / "OLED.ino").read_text(encoding="utf-8"), "static bool probeOLED()")
        ota = (src / "OTGW-ModUpdateServer-esp32.h").read_text(encoding="utf-8")
        ota = ota[ota.index("    // Feed the SECONDARY external 0x26 watchdog"):]
        ota = ota[:ota.index("    size_t written = Update.write")]
        header = (ROOT / "src/libraries/Platform/src/boards.h").as_posix()
        pre = r'''
#include <cstdint>
#include <cstdio>
#include <cstddef>
#define ESP32 1
#define BOARD_MACRO 1
#include "BOARD_HEADER"
#define F(x) x
#define OTDebugTln(x) ((void)0)
static int wireCalls = 0, subscriptions = 0;
struct FakeWire {
  void begin(int, int) { ++wireCalls; }
  void beginTransmission(int) { ++wireCalls; }
  void write(int) { ++wireCalls; }
  int endTransmission() { ++wireCalls; return 0; }
} Wire;
int activeI2cSda() { return PIN_I2C_SDA; }
int activeI2cScl() { return PIN_I2C_SCL; }
static bool s_twdtReady = false;
using esp_err_t = int;
constexpr int ESP_OK = 0, ESP_ERR_INVALID_STATE = 1, OLED_ADDR = 0x3c;
struct esp_task_wdt_config_t { int timeout_ms; int idle_core_mask; bool trigger_panic; };
int esp_task_wdt_reconfigure(const esp_task_wdt_config_t*) { return ESP_OK; }
void esp_task_wdt_init(const esp_task_wdt_config_t*) {}
int esp_task_wdt_status(void*) { return ESP_ERR_INVALID_STATE; }
void esp_task_wdt_add(void*) { ++subscriptions; }
'''.replace("BOARD_MACRO", board).replace("BOARD_HEADER", header)
        code = pre + "\nvoid bootI2c() {\n" + boot + "}\n" + wd + "\n" + oled
        code += "\nvoid otaI2c() {\n" + ota + "}\n"
        code += r'''
int main() {
  char reason[32]; bootI2c(); initWatchDog(reason, sizeof(reason));
  bool display = probeOLED(); otaI2c();
  std::printf("%d %d %d %d\n", wireCalls, subscriptions, (int)display, (int)s_twdtReady);
}
'''
        with tempfile.TemporaryDirectory() as tmp:
            cpp = Path(tmp) / "i2c.cpp"
            cpp.write_text(code, encoding="utf-8")
            exe = compile_cpp(cpp, Path(tmp) / ("i2c.exe" if os.name == "nt" else "i2c"))
            if exe is None:
                self.skipTest("no host C++ compiler")
            result = subprocess.run([str(exe)], check=True, capture_output=True, text=True)
        return tuple(map(int, result.stdout.split()))

    def test_custom_never_uses_i2c_but_keeps_primary_watchdog(self):
        self.assertEqual(self.run_board("BOARD_CUSTOM_ESP32"), (0, 1, 0, 1))

    def test_existing_otgw32_keeps_i2c_and_watchdog(self):
        wire, subscriptions, display, ready = self.run_board("BOARD_NODOSHOP_ESP32")
        self.assertGreater(wire, 0)
        self.assertEqual((subscriptions, display, ready), (1, 1, 1))


if __name__ == "__main__":
    unittest.main()
