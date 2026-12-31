# 危険海域警告 Profile

この Profile は、危険海域への接近と注意海域への進入を端末で判定し、警告と注意喚起を出す。危険海域は進行方向に見て少なくとも 500 m 以内に近づいたとき警告する。注意海域は入ったとき注意喚起する。

この文書は危険海域警告の規範 Profile である。読者はここから実装できる。ガイドライン本文の引用は Informative であり、[同梱 PDF](../citations/mlit-guideline.pdf) が正本、[条項索引](../citations/clauses.md) が全条項の索引、[抜き出し](../citations/guideline.md) がこの Profile が使う条項の抜き出しである。引用と、このリポジトリの解釈は混ぜない。

地位は規範である。実行可能仕様は [src/proximity_spec/hazard.py](../src/proximity_spec/hazard.py) と [src/proximity_spec/hazard_scenarios.py](../src/proximity_spec/hazard_scenarios.py)、この Profile の適合試験は [tests/test_hazard_scenarios.py](../tests/test_hazard_scenarios.py) にある。条項との対応は [条項追跡](trace.md) にある。導出要求は [導出要求](decisions.md) にある。他船接近警告は別 Profile である。

## 範囲

対象は、危険海域ポリゴンと注意海域ポリゴン、接近判定、進入判定、表示と音の振る舞い、通信途絶、先読み済みデータの例外である。

## 役割

- 端末は自船の測位と海域カタログを持ち、接近と進入を判定し、観測 `HazardView` を出す。
- カタログは運用者が用意する。Profile はポリゴンと種類ラベルの形だけを要求する。

## 既決制約

数値と選択は次のとおり固定する。実験で選んだ理由は [実験記録](../docs/experiments.md) にある。

| 名前 | 値 | 意味 |
| --- | --- | --- |
| `LOOK_M` | 500 | 危険海域の見通し距離。単位はメートル。境界までの距離 |
| 低速 | 1.0 ノット未満 | このとき進行方向の見通しは使わない |
| `FAIL_LIMIT` | 3 | 連続通信失敗の回数 |
| `STALE_S` | 9 | 通信途絶の秒数 |
| 距離 | 自船位置からポリゴン境界まで。内側と境界上は 0 | 重心距離は使わない |
| 進行方向 | GPS の `heading_deg` | 他船接近警告と同じ理由で 2 点計算は使わない |
| 注意進入 | 境界を含め内側に入ったとき | 50 m 先読みは使わない |

仮定は次のとおりである。

| 仮定 | 内容 |
| --- | --- |
| GPS誤差 | 海上のスマートフォン GPS 誤差は概ね 20 m |
| カタログ | 網羅ではない。利用規約 G の趣旨をユーザーへ示す |

## データ

測位は `Fix` と同形である。位置、取得時刻、任意の速さ、任意の向きを持つ。

海域は次の型で表す。

- `AreaKind` は `hazard` または `caution`
- `Area` は `area_id`、`kind`、閉じた `ring`（`LatLon` の列。ポリゴン）、`type_label`

壊した変種用の `HazardBrokenFlags` は次のとおり。

- `radius_only` … 境界距離だけで 500 m 以内を警告する
- `caution_lookahead_50` … 注意海域に 50 m 先読みで入る前から注意する
- `mute_clears_display` … 警告停止後に接近が続いても表示を消す

端末が出す観測 `HazardView` は次のとおり。

- `warning_active` … 危険接近警告が有効か
- `warning_muted` … 音と振動を止めたか
- `display_kept` … 停止後も接近が続く間、画面を残すか
- `hazards` … 各危険海域の `area_id`、`type_label`、`highlight`、その海域で `warning` か
- `cautions` … 各注意海域の `area_id`、`type_label`、`highlight`、その海域に `entered` か
- `caution_alert` … 注意海域に入っているか
- `link` … `ok` または `lost`
- `preload_covers` … 先読み済みカバレッジが自船と 500 m 見通しを覆うか
- `catalog_incomplete` … カタログが網羅でないことを示す

`highlight` の参照実装は危険で `red`、注意で `orange_yellow` である。

## 判定

観測の時刻を `now` とする。

### 危険海域の接近

`haz-1-warn-500` に対応する。ポリゴンは `AreaKind.hazard` である。

境界距離 `d` は、自船位置からポリゴン境界までの最短距離である。内側または境界上なら `d = 0`。

進行方向の見通しが使えるときは、速さが 1.0 ノット以上で `heading_deg` があるときである。

その海域で警告する条件は次のいずれかである。

- `d = 0`
- `d <= 500` かつ、境界上の最近点について、その点へのベクトルを進行方向へ射影した値が 0 より大きい

進行方向の見通しが使えないときは、1.0 ノット未満だけである。そのときは `d <= 500` で警告する。導出理由は [導出要求](decisions.md) の `haz-slow-fallback-radius` である。

半径だけの距離、幅付きコリドル、幅ゼロの半直線は使わない。導出理由は [導出要求](decisions.md) を見る。

警告は接近が続く間、継続する。音と振動は継続して併用する。

![warn_ahead_500 no_warn_abeam_400 no_warn_astern_400 no_warn_ahead_501](figures/hazard-approach.png)

### 注意海域の進入

`haz-2-caution-enter` に対応する。ポリゴンは `AreaKind.caution` である。

進入は、自船がポリゴンの内側または境界上にあるとき真である。境界は含める。導出理由は [導出要求](decisions.md) の `haz-caution-boundary-inclusive` である。

注意喚起は入ったあとに出す。一度だけ音と振動を併用する。

![caution_on_enter no_caution_before_enter](figures/hazard-caution.png)

### 表示と停止

接近中の危険海域は赤系で強調し、危険の種類を示す。進入中の注意海域は橙・黄系で強調し、注意の種類を示す。

`haz-3-mute-keeps-display` に対応する。警告停止後も、接近が継続すると判定される間は表示を続ける。`display_kept` がそれを表す。

![mute_keeps_hazard_display](figures/hazard-mute.png)

### 通信途絶と先読み

`haz-5-show-outage` に対応する。失敗回数が 3 以上、または最終成功から `now` まで 9 秒以上、または成功が一度も無く失敗後 `now` が 9 以上のとき、通常は `link = lost` とし途絶を表示する。途絶しても、手元のカタログによる接近判定と表示は続ける。

`haz-5-preloaded-ok` に対応する。危険海域情報と注意海域情報を先読み済みのカバレッジ多角形があり、自船位置と 500 m 見通し先がその内側にとどまるときは、途絶表示を省略してよい。進行方向の見通しが使えないときは、自船から東西南北 500 m の点がカバレッジ内にあることを見る。`preload_covers` が真のとき `link` は `ok` のままにできる。

先読み判定で進行方向の見通し先は、速さと向きがあるとき境界距離 500 m 先の点とする。導出は [導出要求](decisions.md) の `haz-preload-lookahead` である。

![outage_unless_preloaded](figures/hazard-outage.png)

### 網羅でないこと

`iss-3-terms-g` から導く。`catalog_incomplete` は利用者へ、危険海域と注意海域の情報がすべてを網羅しないことを示す。

## 実行可能仕様

`HazardCore` はカタログ、先読みカバレッジ、時計、途絶カウンタ、停止状態を持つ。`tick` は測位と通信成否を受け、観測を返す。判定の純粋部分は `judge_hazard_view` と `hazard_warning`、`caution_entered` である。ポリゴン演算は自船位置を原点とする局所 east-north で行ってよい。[実験記録](../docs/experiments.md) に理由がある。

他船接近警告の `VesselCore` には状態を載せない。

## 適合

適合試験は [src/proximity_spec/hazard_scenarios.py](../src/proximity_spec/hazard_scenarios.py) の `SCENARIOS` である。各シナリオは真偽を返す。

| シナリオ | 要求 |
| --- | --- |
| `warn_ahead_500` | 進行方向に見て境界 500 m で警告する |
| `no_warn_abeam_400` | 正横 400 m では進行方向見通しでは警告しない |
| `no_warn_astern_400` | 後方 400 m では警告しない |
| `no_warn_ahead_501` | 501 m 先では警告しない |
| `caution_on_enter` | 境界で注意に入る。外側では入らない |
| `no_caution_before_enter` | 進入前は注意を出さない |
| `mute_keeps_hazard_display` | 停止後も接近中は表示を残す |
| `hazard_shows_type_red` | 危険種類と赤系ハイライトを出す |
| `caution_shows_type_warm` | 注意種類と橙黄系ハイライトを出す |
| `outage_unless_preloaded` | 途絶表示は先読みが覆うとき省略できる。覆わないときも接近表示は残す |

壊した変種は、対応するよいシナリオと矛盾しなければならない。

- `radius_only` は正横でも警告する
- `caution_lookahead_50` は進入前に注意を出す
- `mute_clears_display` は停止後に表示を消す

試験は [tests/test_hazard_scenarios.py](../tests/test_hazard_scenarios.py) である。

## 追跡

条項 ID との対応は [条項追跡](trace.md) の危険海域警告の節にある。直接の対応と導出要求を分ける。

| 条項 | この Profile の要求 | 適合試験 |
| --- | --- | --- |
| `haz-1-warn-500` | 進行方向に見て 500 m 以内で警告 | `warn_ahead_500`, `no_warn_ahead_501` |
| `haz-2-caution-enter` | 注意海域に入ったら注意喚起 | `caution_on_enter`, `no_caution_before_enter` |
| `haz-3-mute-keeps-display` | 停止後も接近中は表示 | `mute_keeps_hazard_display` |
| `haz-3-warn-sound` | 継続して音と振動 | 観測上は `warning_active` |
| `haz-3-warn-display` | 赤系強調と危険種類 | `hazard_shows_type_red` |
| `haz-3-caution-sound` | 一度音と振動 | `caution_alert` |
| `haz-3-caution-display` | 橙黄系強調と注意種類 | `caution_shows_type_warm` |
| `haz-5-show-outage` | 3 回または 9 秒で途絶表示 | `outage_unless_preloaded` |
| `haz-5-preloaded-ok` | 先読み海域では途絶表示を省略可 | `outage_unless_preloaded` |
| `iss-3-terms-g` | 導出。網羅でない旨 | `catalog_incomplete` |

`haz-3-methods` は上記方法のまとまりとしてカバーする。