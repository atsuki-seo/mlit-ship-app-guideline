# 判定方法Aの追跡

この文書は規範 Profile と条項台帳の対応である。引用本文は `citations/clauses.md` にある。
未仕様の条項は未仕様のまま残す。導出要求はガイドラインが数値や手順を書いていない項目である。

## 条項から仕様

| 条項 | 種類 | Profile | 仕様の位置 | 要求 | 試験 |
| --- | --- | --- | --- | --- | --- |
| `prox-1a-warn-500` | direct | proximity-warning | 判定 | 500 m 以内で警告する | warn_at_500, no_warn_beyond_500 |
| `prox-3-heading-gps` | direct | proximity-warning | 受信の手順 | GPS の移動向きを暗号文に載せ、その向きで表示する | display_1000 |
| `prox-3-heading-two-point` | direct | proximity-warning | 既決制約 | 2点計算は低速で誤差が大きいので、参照実装は GPS 向きを使う | display_1000 |
| `prox-3-slow-ok` | direct | proximity-warning | 受信の手順 | 1.0 ノット未満では向きを出さない | display_1000 |
| `prox-3-display-1000` | direct | proximity-warning | 判定 | 1000 m 以内を表示する | display_1000, display_across_cell |
| `prox-4-mute-keeps-display` | direct | proximity-warning | 判定 | 警告停止後も危険中は表示と警告有効を残す | mute_keeps_display |
| `prox-5-gps-error` | direct | proximity-warning | 既決制約 | GPS 誤差 20 m は仮定 | なし |
| `prox-5-gps-ok` | direct | proximity-warning | 既決制約 | GPS 誤差 20 m は仮定 | なし |
| `prox-6-period-3s` | direct | proximity-warning | 端末の周期 | 送信間隔は 3 秒以下 | send_period |
| `prox-7-must-fields` | direct | proximity-warning | データ | ID、緯度経度、取得時刻、速さと向きを運ぶ | payload_fields |
| `prox-7-id` | direct | proximity-warning | データ | ⑦の ID は航海仮名とする | payload_fields |
| `prox-7-latlon` | direct | proximity-warning | データ | 緯度経度を暗号文で運ぶ | payload_fields, admin_cannot_read |
| `prox-7-acquired-at` | direct | proximity-warning | データ | 取得時刻は暗号文に残す | payload_fields |
| `prox-7-speed-heading` | direct | proximity-warning | データ | 速さと向きを暗号文に載せる | payload_fields, display_1000 |
| `prox-8a-show-outage` | direct | proximity-warning | 判定 | 3 回または 9 秒で途絶とする | own_outage |
| `prox-8a-hide-or-mark` | direct | proximity-warning | 判定 | 途絶時は他船を隠すか信頼できないと示す | own_outage |
| `prox-8b-peer-stale` | direct | proximity-warning | 判定 | 9 秒未更新は信頼しない | peer_stale |
| `iss-2-personal-def` | derived | proximity-warning | 中継契約 | 管理者観測に緯度経度と船名を出さない | admin_cannot_read |
| `iss-3-terms-f` | derived | proximity-warning | 中継契約 | 位置配信を前提に、中継は平文の緯度経度と船名を持たない | admin_cannot_read |
| `iss-5-store-desirable` | derived | proximity-warning | 蓄積 | 暗号文を 183 日残す。保全した航海は残す | tests/test_vault.py |

## 仕様から条項

| 条項 | 仕様の状態 | Profile |
| --- | --- | --- |
| `prox-1a-warn-500` | covered | proximity-warning |
| `prox-3-heading-gps` | covered | proximity-warning |
| `prox-3-heading-two-point` | partial | proximity-warning |
| `prox-3-slow-ok` | covered | proximity-warning |
| `prox-3-display-1000` | covered | proximity-warning |
| `prox-4-mute-keeps-display` | covered | proximity-warning |
| `prox-5-gps-error` | covered | proximity-warning |
| `prox-5-gps-ok` | covered | proximity-warning |
| `prox-6-period-3s` | covered | proximity-warning |
| `prox-7-must-fields` | covered | proximity-warning |
| `prox-7-id` | covered | proximity-warning |
| `prox-7-latlon` | covered | proximity-warning |
| `prox-7-acquired-at` | covered | proximity-warning |
| `prox-7-speed-heading` | covered | proximity-warning |
| `prox-8a-show-outage` | covered | proximity-warning |
| `prox-8a-hide-or-mark` | covered | proximity-warning |
| `prox-8b-peer-stale` | covered | proximity-warning |
| `iss-2-personal-def` | partial | proximity-warning |
| `iss-3-terms-f` | partial | proximity-warning |
| `iss-5-store-desirable` | partial | proximity-warning |

## 未仕様

未仕様の条項は 55 件である。仕様はまだ書いていない。

| 条項 | 仕様の状態 |
| --- | --- |
| `purpose-must-follow` | unspecified |
| `purpose-equivalent-ok` | unspecified |
| `functions-expected` | unspecified |
| `prox-1b-warn-collision` | unspecified |
| `prox-1b-straight` | unspecified |
| `prox-1b-equivalent` | unspecified |
| `prox-2-ais-a` | unspecified |
| `prox-2-ais-b` | unspecified |
| `prox-2-simple-ais` | unspecified |
| `prox-3-shape-color` | unspecified |
| `prox-3-ais-style-desirable` | unspecified |
| `prox-3-ais-style-visibility` | unspecified |
| `prox-4-sound-vibrate` | unspecified |
| `prox-4-screen-red` | unspecified |
| `haz-1-warn-500` | unspecified |
| `haz-2-caution-enter` | unspecified |
| `haz-3-methods` | unspecified |
| `haz-3-mute-keeps-display` | unspecified |
| `haz-3-warn-sound` | unspecified |
| `haz-3-warn-display` | unspecified |
| `haz-3-caution-sound` | unspecified |
| `haz-3-caution-display` | unspecified |
| `haz-4-collect-hazard` | unspecified |
| `haz-4-collect-caution` | unspecified |
| `haz-5-show-outage` | unspecified |
| `haz-5-preloaded-ok` | unspecified |
| `nav-1-refer-sources` | unspecified |
| `nav-2-overlay` | unspecified |
| `nav-3-route-no-block` | unspecified |
| `nav-3-captain-before` | unspecified |
| `pre-1-refer` | unspecified |
| `pre-1-overlay` | unspecified |
| `pre-2-provide-collected` | unspecified |
| `pre-2-overlay` | unspecified |
| `pre-3-route-and-hazard` | unspecified |
| `pre-3-captain-before` | unspecified |
| `oth-1-local-overlay` | unspecified |
| `oth-1-toggle` | unspecified |
| `oth-2-checklist` | unspecified |
| `oth-3-troubleshoot` | unspecified |
| `oth-4-safety-info` | unspecified |
| `emg-1-118` | unspecified |
| `emg-2-optional-warn` | unspecified |
| `emg-2-no-far-warn` | unspecified |
| `emg-2-official-alert` | unspecified |
| `iss-1-radio-59` | unspecified |
| `iss-3-terms-must` | unspecified |
| `iss-3-terms-a` | unspecified |
| `iss-3-terms-b` | unspecified |
| `iss-3-terms-c` | unspecified |
| `iss-3-terms-d` | unspecified |
| `iss-3-terms-e` | unspecified |
| `iss-3-terms-g` | unspecified |
| `iss-4-map-tos` | unspecified |
| `iss-4-chart-permit` | unspecified |

