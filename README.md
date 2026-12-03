# Editor-textMateWebAssembly-DEMO

VS Code 1.149 の Experimental 設定 2 つを、自分のマシンで比べるためのデモ環境です。

| 設定 | 何をする | 反映 |
| --- | --- | --- |
| `editor.textMateWebAssembly` | シンタックスハイライトを、Rust ポートの WebAssembly 版にする | **Developer: Reload Window が必要** |
| `editor.experimentalGpuAcceleration` | エディタの描画を DOM ではなく GPU にする | 設定した瞬間に切り替わる |

公式の数字は MacBook Pro (M5 Pro / 120 Hz) で測ったものです。この環境で、自分のマシンの結果を確かめます。

- 公式リリースノート: https://code.visualstudio.com/updates/v1_149
- 解説記事（Qiita）: 公開後にリンクを入れます

## 前提

- VS Code **1.149 以降**（デスクトップ版。`Help > About` で確認）
- Python 3（テスト用ファイルの生成と、設定の切り替えに使います）
- Codespaces やブラウザ版では、GPU の比較ができません。手元のデスクトップで試してください

## セットアップ

```bash
git clone https://github.com/srohoman-bot/Editor-textMateWebAssembly-DEMO.git
cd Editor-textMateWebAssembly-DEMO
python3 generate_test_files.py
code .
```

`perf-testdata/` に、次のファイルができます（`.gitignore` 済み）。

| ファイル | 大きさ | 使い道 |
| --- | --- | --- |
| `huge.ts` | 約 8 MB / 20 万行 | ハイライト比較（公式で 2.7 倍の TypeScript） |
| `huge.css` | 約 7 MB / 20 万行 | ハイライト比較（公式で 1.3 倍。伸びが小さい言語） |
| `huge.json` | 約 3.5 MB / 24 万行 | ハイライト比較（公式で 1.6 倍） |
| `longlines.js` | 約 12 MB / 2,020 行 / 最長 約 5,900 文字 | GPU 描画の比較（長い行・折り返しなし） |
| `mixed.md` | 数 KB | 日本語と英数字が混ざる行のカーソル位置の確認 |

VS Code の「大きいファイルの最適化」（約 20 MB / 約 30 万行を超えるとハイライトを切る）と、1 行 10,000 文字の描画上限に、どちらも引っかからない大きさにしてあります。

## 設定の切り替え

`.vscode/settings.json` を書き換えるスクリプトを用意しています。

```bash
python3 toggle.py baseline   # 両方 off（従来）
python3 toggle.py wasm       # WebAssembly ハイライトだけ on
python3 toggle.py gpu        # GPU レンダリングだけ on
python3 toggle.py both       # 両方 on
python3 toggle.py status     # 現在の値
```

`wasm` と `both` のあとは、`Developer: Reload Window` を実行してください。手で `settings.json` を編集しても同じです。

比較するときは、片方ずつ変えます。両方を同時に変えると、どちらの効果か分からなくなります。

## 計測 A: WebAssembly ハイライト

1. `python3 toggle.py baseline` → `Developer: Reload Window`
2. `perf-testdata/huge.ts` を開く
3. コマンドパレットで `Developer: Force Retokenize` を実行する。全行のトークン化が終わって操作できるようになるまでの秒数を測る（3 回）
4. `python3 toggle.py wasm` → `Developer: Reload Window`
5. `View > Output`（Ctrl+Shift+U）で **Window** を選び、次のログが出ていることを確認する

   ```text
   [TextMate] using the WebAssembly build of vscode-textmate
   ```

6. 手順 2〜3 を同じ条件で繰り返す
7. `huge.css` と `huge.json` でも同じことをして、言語ごとの差を見る

## 計測 B: GPU レンダリング

1. `python3 toggle.py baseline`（再読み込みは不要。すでに baseline なら、そのまま）
2. `perf-testdata/longlines.js` を開く。他のエディタは閉じる
3. `Developer: Open Process Explorer` を横に並べる
4. エディタをクリックして、**Page Down を 5 秒間押しっぱなし**にする。その間の `window`（レンダラー）の CPU % を読む（3 回）
5. `python3 toggle.py gpu` に切り替える
6. `Help > Toggle Developer Tools` の Console で、新しい描画が動いているか確認する

   ```js
   !!document.querySelector('.editorView-experimental-canvas')
   ```

   `true` なら GPU 描画、`false` なら DOM 描画に戻っています（Console にエラーが出ていれば、それも記録）
7. 手順 3〜4 を同じ条件で繰り返す

## 確認 C: 日本語混在行のカーソル位置

[microsoft/vscode#351715](https://github.com/microsoft/vscode/issues/351715) の再現確認です。

1. `perf-testdata/mixed.md` を開き、`gpu` を `off` / `on` で切り替える
2. 各行の末尾（End キー）にカーソルを置いて、最後の文字の直後に来ているか見る
3. フォント、`editor.fontSize`、`window.zoomLevel`、OS の表示倍率を記録する（Windows の 125% 表示と小数のフォントサイズで報告されている）

あわせて、文字のにじみ（[#351651](https://github.com/microsoft/vscode/issues/351651)）も、拡大して見比べてください。

## 記録用テンプレート

| 項目 | 内容 |
| --- | --- |
| OS / CPU / メモリ / GPU | |
| ディスプレイ（解像度 / リフレッシュレート / 表示倍率） | |
| VS Code（`Help > About` の Version と Commit） | |

| ファイル | 設定 | 1 回目 | 2 回目 | 3 回目 | 平均 |
| --- | --- | --- | --- | --- | --- |
| `huge.ts`（Force Retokenize の秒数） | baseline | | | | |
| `huge.ts` | wasm | | | | |
| `huge.css` | baseline | | | | |
| `huge.css` | wasm | | | | |
| `huge.json` | baseline | | | | |
| `huge.json` | wasm | | | | |
| `longlines.js`（スクロール中の CPU %） | baseline | | | | |
| `longlines.js` | gpu | | | | |

## 計測のコツ

- 拡張機能の影響を減らすため、拡張機能を無効にした専用プロファイル（`Profiles: Create Profile`）で測る
- 他のアプリを閉じて、電源につなぐ。ノート PC は省電力モードをオフにする
- ウィンドウの大きさ、フォントサイズ、ズームレベルは、比較する間ずっと同じにする
- 60 Hz のディスプレイでは、どちらも 60 fps に張り付きやすいので、fps ではなく CPU 時間で比べる

## 元に戻す

```bash
python3 toggle.py baseline
```

`wasm` を戻したときは、`Developer: Reload Window` が必要です。

## 注意

2 つとも **Experimental** です。設定名や挙動は今後変わる可能性があります。ハイライトの色が従来と違うときは、[microsoft/vscode の Issue](https://github.com/microsoft/vscode/issues) で報告を求められています。
