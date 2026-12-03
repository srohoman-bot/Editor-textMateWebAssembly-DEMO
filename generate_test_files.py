#!/usr/bin/env python3
"""VS Code 1.149 のエディタ性能検証用に、テスト用ファイルを作る。

  python generate_test_files.py [出力先ディレクトリ]   # 省略時は ./perf-testdata

  huge.ts       約20万行の TypeScript。シンタックスハイライトの比較用（公式で 2.7 倍の言語）
  huge.css      約20万行の CSS。伸びが小さい言語の比較用（公式で 1.3 倍）
  huge.json     約24万行の JSON。伸びが小さい言語の比較用（公式で 1.6 倍）
  longlines.js  1行が約6,000文字の行を約2,000行。GPU レンダリングの比較用
  mixed.md      日本語と英数字が混ざった行。カーソル位置のずれの確認用

VS Code の「大きいファイルの最適化」(editor.largeFileOptimizations) は、
約20MB または約30万行を超えるとハイライトを切る。それより小さく収めてある。
1行は editor.stopRenderingLineAfter の既定 10,000 文字より短くしてある。
"""
import json
import sys
from pathlib import Path

out = Path(sys.argv[1] if len(sys.argv) > 1 else "perf-testdata")
out.mkdir(parents=True, exist_ok=True)

# huge.ts: クラス1つが10行 x 20,000 = 約20万行
with open(out / "huge.ts", "w", encoding="utf-8") as f:
    for i in range(20000):
        f.write(
            f"/** Widget {i} の説明コメント */\n"
            f"export class Widget{i} implements IWidget<number> {{\n"
            f"\tprivate readonly value{i}: number = {i};\n"
            f"\tprivate cache = new Map<string, Array<number>>();\n"
            f"\tcompute(x: number, y?: string): number {{\n"
            f"\t\tconst label = `widget-{i}-${{this.value{i}}}-${{y ?? 'none'}}`;\n"
            f"\t\tif (this.cache.has(label)) {{ return this.cache.get(label)![0]; }}\n"
            f"\t\treturn x * this.value{i} + {i};\n"
            f"\t}}\n"
            f"}}\n"
        )

# huge.css: ルール1つが10行 x 20,000 = 20万行
with open(out / "huge.css", "w", encoding="utf-8") as f:
    for i in range(20000):
        f.write(
            f".widget-{i} > .item:nth-child({i % 7 + 1}):not(.disabled)::after {{\n"
            f"  color: rgba({i % 256}, {(i * 3) % 256}, {(i * 7) % 256}, 0.{i % 9 + 1});\n"
            f"  background: linear-gradient(to right, #{i % 4096:03x}, #fff);\n"
            f"  margin: {i % 16}px {i % 8}px;\n"
            f"  transform: translate({i % 50}px, -{i % 30}px) scale(1.{i % 9});\n"
            f"  font-family: 'Segoe UI', sans-serif;\n"
            f"  content: \"item {i}\";\n"
            f"  transition: opacity .{i % 9 + 1}s ease-in-out;\n"
            f"  /* rule {i} */\n"
            f"}}\n"
        )

# huge.json: オブジェクト1つが10行 x 20,000 = 20万行
with open(out / "huge.json", "w", encoding="utf-8") as f:
    f.write("[\n")
    for i in range(20000):
        obj = {
            "id": i,
            "name": f"widget-{i}",
            "enabled": i % 2 == 0,
            "score": i / 7,
            "tags": ["a", "b", f"t{i % 10}"],
            "note": None,
        }
        text = json.dumps(obj, indent=2, ensure_ascii=False)
        f.write(text.replace("\n", "\n  ").join(["  ", ""]))
        f.write(",\n" if i < 19999 else "\n")
    f.write("]\n")

# longlines.js: 1行に式を詰め込む。ファイルは約12MB
stmt = "".join(
    f"var v{k}=function(a,b){{return a*{k}+b/{k + 1}}};" for k in range(130)
)
with open(out / "longlines.js", "w", encoding="utf-8") as f:
    for n in range(2000):
        f.write(f"// line {n}\n" if n % 100 == 0 else "")
        f.write(stmt.replace("var v", f"var l{n}_") + "\n")

# mixed.md: 日本語 + ASCII の混在行
with open(out / "mixed.md", "w", encoding="utf-8") as f:
    f.write("# 日本語と ASCII の混在テスト\n\n")
    for n in range(50):
        f.write(f"- [ ] 検証{n}: 日本語の文章の途中に English words と code を混ぜる editor.test{n}\n")

for p in sorted(out.iterdir()):
    lines = sum(1 for _ in open(p, encoding="utf-8"))
    longest = max(len(l) for l in open(p, encoding="utf-8"))
    print(f"{p.name:14} {p.stat().st_size / 1e6:6.1f} MB  {lines:>8,} 行  最長 {longest:,} 文字")
