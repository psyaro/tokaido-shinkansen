# 東海道・山陽新幹線 運賃・料金計算ページ

東海道・山陽新幹線（東京〜博多 35駅）の任意の2駅間について、
**営業キロ（キロ程）／運賃／自由席特急料金／指定席特急料金（通常期）** を計算します。

`index.html` 1ファイルだけで動作します（データを埋め込み済み）。

## 公開方法（GitHub Pages）

1. GitHub で新しいリポジトリを作成（例: `tokaido-shinkansen`）。
2. `index.html` をリポジトリ直下に push する。
   ```sh
   git init
   git add index.html
   git commit -m "Add Shinkansen fare calculator"
   git branch -M main
   git remote add origin https://github.com/<ユーザー名>/tokaido-shinkansen.git
   git push -u origin main
   ```
3. リポジトリの **Settings → Pages** で、Source を `Deploy from a branch`、
   Branch を `main` / `/ (root)` に設定して保存。
4. 数分後に `https://<ユーザー名>.github.io/tokaido-shinkansen/` で公開されます。

> 公開に必要なのは `index.html` のみです。`parse.py` / `build.py` / `data.json` は
> 元データから `index.html` を再生成するための開発用ファイルです（公開不要）。

## データの作り直し

元の HTML から再生成する場合:

```sh
python parse.py   # 2つの元HTML → data.json
python build.py   # data.json → index.html（データ埋め込み）
```

## データについて

- **キロ程（実キロ）**：新幹線の実際の距離。**営業キロ**：運賃・料金計算に使う距離
  （東海道・山陽新幹線では在来線換算のため実キロより長い）。特急料金の距離帯は営業キロで判定。
- **指定席特急料金** … 東海旅客鉄道株式会社 旅客営業規則「別表第2号ツ 新幹線指定席特急料金」
  （`table.txt`）を正とする基準額（通常期）。閑散期 −200円、繁忙期 +200円、最繁忙期 +400円。
- **自由席特急料金** … 指定席特急料金（通常期）の 530円引き（通年同額）。
- **運賃** … 既存データ（情報新幹線）より。小倉〜博多の誤植“11,410”は 1,140円 に補正済み。
- 基準額のため、【のぞみ】【みずほ】の加算料金は反映していません。
- **特定特急料金区間** … 公式表の指定席が距離帯の標準額より安い区間（名阪間・山陽の競争区間、新大阪〜博多など）と、
  jr-shinkansen 料金表で斜字※が付く短距離自由席特定区間を抽出し、🚩 でラベル表示します（料金は基準額のまま）。
- **100km換算単価** … 各料金 ÷ 営業キロ × 100 を併記します。
- 実際の発売額・最新の改定額と異なる場合があります。利用前に各社公式情報をご確認ください。

### 公式料金表（PDF）の取り込み

PDF（別表第2号ツ）はパスワード保護のため、`qpdf` で解除し `pdftotext -table` で
`table.txt` を作成しています（`parse.py` がこれを読み込みます）。

```sh
qpdf --decrypt 000045002.pdf decrypted.pdf
pdftotext -table -enc UTF-8 decrypted.pdf table.txt
```
