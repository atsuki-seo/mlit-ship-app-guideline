# 他船接近警告 Profile

この Profile は、他船が一定距離以内に近づいた場合に警告する。他船が 500 m 以内に近づいた場合に警告する。

この文書は他船接近警告の規範 Profile である。読者はここから実装できる。ガイドライン本文の引用は Informative であり、[同梱 PDF](../citations/mlit-guideline.pdf) が正本、[条項索引](../citations/clauses.md) が全条項の索引、[抜き出し](../citations/guideline.md) がこの Profile が使う条項の抜き出しである。引用と、このリポジトリの解釈は混ぜない。

地位は規範である。形式仕様は [formal/](../formal/)、実行可能仕様は [src/proximity_spec/](../src/proximity_spec/)、参照実装は [src/proximity_warn/](../src/proximity_warn/)、この Profile の適合試験は [tests/](../tests/) にある。条項との対応は [条項追跡](trace.md) にある。導出要求は [導出要求](decisions.md) にある。

## 範囲

対象は、他船が一定距離以内に近づいた場合に警告する判定、通信、途絶、秘匿、蓄積である。

## 役割

- 端末は自船の位置を取り、中継へ送り、他船を受け、距離と鮮度から警告と表示の状態を出す。
- 中継は公開文書を置き、購読セルの文書を返す。中継は平文の緯度経度と船名を持たない。
- 近傍の正規利用者は、表示のために詳細位置を復号できる。
- 管理者は粗いセル、仮名、公開鍵、暗号文、更新時刻を見られる。緯度、経度、船名、取得時刻は見られない。

## 既決制約

数値と選択は次のとおり固定する。実験で選んだ理由は [実験記録](../docs/experiments.md) にある。

| 名前 | 値 | 意味 |
| --- | --- | --- |
| `WARN_M` | 500 | 警告距離。単位はメートル |
| `DISPLAY_M` | 1000 | 表示距離。単位はメートル |
| `SEND_PERIOD_S` | 3 | 送信間隔の上限。単位は秒 |
| `STALE_S` | 9 | 未更新と途絶の秒数 |
| `FAIL_LIMIT` | 3 | 連続通信失敗の回数 |
| geohash 精度 | 5 | 中継セルの粗さ |
| 購読セル | 自セルと隣接を含む最大9セル | 半径1000 m の取りこぼしを避ける |
| 移動向き | GPS の移動向きを暗号文に載せる | 2点計算は低速で誤差が大きい |
| 遅い速さ | 1.0 ノット未満 | このとき向きを出さない |
| 9秒判定の時計 | 受信時刻 | 取得時刻は暗号文に残す |
| 保管期間 | 183日 | ガイドラインは「一定期間」とだけ書く |
| 距離 | 球面距離。地球半径 6371000 m | 参照実装の `distance_m` |
| 時計 | 注入した整数秒 | 試験の再現 |

仮定は次のとおりである。コアの距離判定には混ぜない。

| 仮定 | 内容 |
| --- | --- |
| GPS誤差 | 海上のスマートフォン GPS 誤差は概ね 20 m。条項は `prox-5-gps-error` |
| 理想暗号 | 鍵が無い相手は暗号文から平文を得られない |
| ハードウェア鍵 | 秘密鍵は端末外に出ない |
| 解析SDK | 位置を解析SDKへ送らない |
| Firestore | 適合の対象はエミュレータである。本番の待ち時間は見ない |

## データ

位置は緯度と経度である。測位は位置、取得時刻、任意の速さ、任意の向きである。

通信する平文は JSON オブジェクトである。必須キーは次のとおり。

- `lat`
- `lon`
- `acquired_at`
- `speed_kn`
- `heading_deg`
- `vessel_name`
- `registration`

ガイドラインの識別子欄は、この仕様では航海仮名 `pseudonym` とする。船名と登録番号は暗号文の中に置く。

中継の公開文書は次の欄だけを持つ。

- `cell`
- `pseudonym`
- `public_key`
- `ciphertext`
- `wrapped_keys`
- `updated_at`

`acquired_at` は公開欄に置かない。壊した変種だけが `plaintext_lat`、`plaintext_lon`、`plaintext_name` を足す。

![admin_cannot_read payload_fields](figures/proximity-admin.png)

端末が出す観測は次のとおり。

- 自船リンクは `ok` または `lost`
- 警告が有効か
- 警告を止めたか
- 他船ごとに、仮名、位置、向き、距離、信頼、警告、表示

信頼は `trusted` または `unreliable` である。

## 中継契約

中継は次の操作を持つ。

- `publish(presence)` は公開文書を置く。同じセルと仮名なら置き換える。
- `list_cells(cells)` は指定セルの公開文書を返す。
- `remove(cell, pseudonym)` は文書を消す。
- `admin_view()` は管理者観測を返す。観測はセル、仮名、公開鍵、暗号文、更新時刻を持つ。漏洩欄は通常は空である。

メモリ中継と Firestore エミュレータ中継は、この契約を同じにする。Firestore の置き場は `cells/{geohash5}/vessels/{pseudonym}` である。セル文書は `{id: cell}` でよい。

`FIRESTORE_EMULATOR_HOST` が無いとき、Firestore 中継は起動を拒否する。

## 暗号

端末は X25519 の鍵対を持つ。送信のたびに 32 バイトの内容鍵を作る。

平文は AES-GCM で暗号化する。暗号文は 12 バイト nonce のあとに本体を置く。

内容鍵は受信者の公開鍵へ包む。包みは一時 X25519 公開鍵 32 バイトと、HKDF-SHA256 で作った鍵による AES-GCM 暗号文である。HKDF の info は `proximity-warn-wrap` である。

送信者は、購読セルにいる他船と自分の仮名へ内容鍵を包む。受信者は自分宛ての包みだけを開ける。開けない文書は捨てる。

![payload_fields admin_cannot_read](figures/proximity-wrap.png)

## 端末の周期

時計は整数秒である。`tick` は次の順で動く。

1. 測位があれば自船の最新測位にする。
2. 前回送信から 3 秒以上経つか、まだ送っていなければ送信時刻である。
3. 送信でき、最新測位があるなら公開する。成功したら失敗回数を 0 にし、最終成功時刻を今にする。
4. 送信時刻なのに送れない、または受信できないなら、その tick の通信失敗とする。
5. 受信できるなら他船を取り込む。
6. 通信失敗なら失敗回数を 1 増やす。送信失敗と受信失敗が同じ tick でも 1 回である。
7. 観測を返す。

![send_period](figures/proximity-tick.png)

公開の手順は次のとおり。

1. 測位から精度5の geohash を作る。
2. セルが変わったら、旧セルの自分の文書を消す。
3. 平文を暗号化し、購読セルの他船へ鍵を包む。
4. 公開文書を置く。`updated_at` は今の時刻である。
5. 同じ平文の暗号文を保管庫へ足す。

購読セルは、既決どおり自セルと隣接である。

受信の手順は次のとおり。

1. 自船測位とセルが無ければ何もしない。
2. 購読セルの文書を読む。自分の仮名は飛ばす。
3. 自分宛ての包みが無ければ飛ばす。
4. 復号した位置、速さ、向き、取得時刻を持つ。
5. 速さが 1.0 ノット未満なら向きを空にする。
6. 同じ取得時刻の再受信では、以前の受信時刻を保つ。新しい取得時刻なら受信時刻を今にする。

## 判定

観測の時刻を `now` とする。

自船リンクが `lost` になる条件は次のいずれかである。

- 失敗回数が 3 以上
- 最終成功時刻があり、`now` との差が 9 以上
- 最終成功時刻が無く、失敗回数が 1 以上で、`now` が 9 以上

他船の距離は自船位置との球面距離である。

他船が古い条件は、`now - received_at >= 9` である。取得時刻は使わない。

他船の信頼は、古くなければ `trusted`、古ければ `unreliable` である。自船が `lost` なら、表示対象の他船は `unreliable` とする。

表示は距離が 1000 m 以下で、かつ自船が `lost` でないとき真である。自船が `lost` のときは、表示を消すか、信頼できないと示す。参照実装は表示を消す。

警告は、表示でき、距離が 500 m 以下で、信頼が `trusted` で、自船が `lost` でないとき真である。どれか一隻でも警告なら、自船の警告は有効である。

警告停止は警告音を止める操作の代わりである。停止後も、危険が続く間は警告有効と他船表示を残す。

![warn_at_500 no_warn_beyond_500 display_1000](figures/proximity-distance.png)

![own_outage peer_stale](figures/proximity-outage.png)

![mute_keeps_display](figures/proximity-mute.png)

## 蓄積

保管庫の記録は航海 ID、記録時刻、暗号文、保全フラグを持つ。

183 日経った記録は消す。保全した航海の記録は残す。

ガイドラインはサーバー蓄積を望ましいと書く。参照実装の保管庫は端末側の暗号文である。

## 適合

適合試験は [src/proximity_spec/scenarios.py](../src/proximity_spec/scenarios.py) の `SCENARIOS` である。各シナリオは中継を受け取り、真偽を返す。参照実装の試験は [src/proximity_warn/scenarios.py](../src/proximity_warn/scenarios.py) がメモリ中継を既定にする。

メモリ中継と Firestore エミュレータで、同じシナリオが同じ合否になること。どちらも真であること。

| シナリオ | 要求 |
| --- | --- |
| `warn_at_500` | 500 m で警告する |
| `no_warn_beyond_500` | 500 m を超え 1000 m 以内では警告せず表示する |
| `display_1000` | 1000 m の他船を向き付きで表示する |
| `display_across_cell` | セル境界をまたぐ 1000 m 以内を表示する |
| `mute_keeps_display` | 警告停止後も危険中は表示と警告有効を残す |
| `send_period` | 0 秒と 3 秒に送る |
| `own_outage` | 連続失敗のあと自船リンクが `lost` になり、他船を隠すか信頼できないとする |
| `peer_stale` | 9 秒未更新の他船を信頼しない |
| `payload_fields` | 仮名、位置、向き、取得時刻が届く |
| `admin_cannot_read` | 管理者観測に緯度経度と船名が出ない |

壊した変種は失敗しなければならない。

- 平文中継は管理者が位置を読める
- 送信停止は周期を破る
- 古い他船を信頼し続ける
- 管理者に位置を見せる

形式仕様の壊した変種も失敗しなければならない。

- [formal/ProximityPlain.cfg](../formal/ProximityPlain.cfg) は `NoPlaintext` を破る
- [formal/ProximityStop.cfg](../formal/ProximityStop.cfg) は `MustSend` を破る
- [formal/ProximityStale.cfg](../formal/ProximityStale.cfg) は `StaleMeansUntrusted` を破る
- [formal/ProximityAdmin.cfg](../formal/ProximityAdmin.cfg) は `AdminBlind` を破る
- [formal/wrap_broken.pv](../formal/wrap_broken.pv) は `not attacker(latlon[])` が偽
- [formal/pseudonym_broken.pv](../formal/pseudonym_broken.pv) は `not attacker(vessel[])` が偽

正しいモデルは次を満たす。

- [formal/Proximity.cfg](../formal/Proximity.cfg) で TLC がエラー無し。到達状態は 13
- [formal/wrap.pv](../formal/wrap.pv) で `not attacker(latlon[])` と `not attacker(vessel[])` が真

シミュレーションは同じ入力なら同じ件数を返す。入力 `vessels=10000, neighbors_avg=10, cells=200, seconds=30, tick_s=1` の件数は、メッセージ 110000、購読セル 90000、読み取り増幅 1100000、鍵包み 1100000、tick 30 である。

## 追跡

条項 ID との双方向の対応は [条項追跡](trace.md) にある。直接の対応と導出要求を分ける。

| 条項 | この Profile の要求 | 適合試験 | TLA+ | ProVerif |
| --- | --- | --- | --- | --- |
| `prox-1a-warn-500` | 500 m 以内で警告 | `warn_at_500`, `no_warn_beyond_500` | `WarnWhenClose` | 判定は端末 |
| `prox-3-display-1000` | 1000 m 以内を表示し、向きを付ける | `display_1000`, `display_across_cell` | `CellClean` | 表示は端末 |
| `prox-4-mute-keeps-display` | 停止後も危険中は表示を残す | `mute_keeps_display` | なし | なし |
| `prox-5-gps-error` | GPS 誤差 20 m は仮定 | 仮定 | 仮定 | 仮定 |
| `prox-6-period-3s` | 送信間隔は 3 秒以下 | `send_period` | `MustSend` | なし |
| `prox-7-must-fields` | ID、緯度経度、取得時刻、速さと向きを運ぶ。平文は中継に置かない | `payload_fields`, `admin_cannot_read` | `NoPlaintext`, `KeyAligned` | `attacker(latlon)`, `attacker(vessel)` |
| `prox-8a-show-outage` | 3 回または 9 秒で途絶とし、他船を隠すか信頼できないと示す | `own_outage` | 自船途絶は適合試験 | なし |
| `prox-8b-peer-stale` | 9 秒未更新は信頼しない | `peer_stale` | `StaleMeansUntrusted` | なし |
| `iss-5-store-desirable` | 導出。暗号文を 183 日残す。保全した航海は残す | [tests/test_vault.py](../tests/test_vault.py) | なし | なし |
| `iss-2-personal-def`, `iss-3-terms-f` | 導出。管理者観測に緯度経度と船名を出さない | `admin_cannot_read` | `AdminBlind`, `AdminSeesOnlyCoarse` | `attacker(latlon)`, `attacker(vessel)` |

粗いセルと更新時刻は管理者に見えてよい。

## 形式仕様

[formal/Proximity.tla](../formal/Proximity.tla) は船の送信、距離、セル、鍵、鮮度、警告を小さな状態で持つ。不変条件は `NoPlaintext`、`AdminBlind`、`AdminSeesOnlyCoarse`、`MustSend`、`StaleMeansUntrusted`、`WarnWhenClose`、`CellClean`、`KeyAligned` である。

[formal/wrap.pv](../formal/wrap.pv) は鍵包みと航海仮名を持つ。管理者相当の攻撃者は通信路を見る。

## 実行可能仕様

[src/proximity_spec/](../src/proximity_spec/) が実行可能仕様である。規範の数値と手順は、このパッケージの動作と一致させる。食い違うときはこの文書を先に直し、試験で固定する。

## 参照実装

[src/proximity_warn/](../src/proximity_warn/) が参照実装である。中継は `RelayPort`、外部の位置情報源は `PositionSource` で差し替える。メモリ中継、Firestore エミュレータ中継、台本の位置情報源が現在の adapter である。
