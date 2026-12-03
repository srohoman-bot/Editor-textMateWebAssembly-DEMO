#!/usr/bin/env python3
"""デモ用に .vscode/settings.json の Experimental 設定を切り替える。

  python toggle.py baseline   # 両方 off（従来）
  python toggle.py wasm       # editor.textMateWebAssembly だけ on
  python toggle.py gpu        # editor.experimentalGpuAcceleration だけ on
  python toggle.py both       # 両方 on
  python toggle.py status     # 現在の値を表示

wasm と both のあとは、VS Code で Developer: Reload Window が必要。
gpu だけの切り替えは再読み込み不要で、開いているエディタがその場で切り替わる。
"""
import json
import sys
from pathlib import Path

SETTINGS = Path(__file__).parent / ".vscode" / "settings.json"
WASM = "editor.textMateWebAssembly"
GPU = "editor.experimentalGpuAcceleration"

MODES = {
    "baseline": (False, "off"),
    "wasm": (True, "off"),
    "gpu": (False, "on"),
    "both": (True, "on"),
}

mode = sys.argv[1] if len(sys.argv) > 1 else "status"
if mode not in (*MODES, "status"):
    sys.exit(__doc__)

settings = json.loads(SETTINGS.read_text(encoding="utf-8"))

if mode != "status":
    settings[WASM], settings[GPU] = MODES[mode]
    SETTINGS.write_text(json.dumps(settings, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

print(f"{WASM}: {settings.get(WASM, False)}")
print(f"{GPU}: {settings.get(GPU, 'off')}")
if mode in ("wasm", "both"):
    print("→ VS Code で Developer: Reload Window を実行してください")
