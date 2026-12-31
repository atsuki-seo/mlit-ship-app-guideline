# 条項追跡

この文書は規範 Profile と条項台帳の対応である。引用本文は [条項索引](../citations/clauses.md) にある。
導出要求はガイドラインが数値や手順を書いていない項目である。

## 危険海域警告（条項から仕様）

| 条項 | 種類 | Profile | 仕様の位置 | 要求 | 試験 |
| --- | --- | --- | --- | --- | --- |
| `haz-1-warn-500` | direct | hazard-area-warning | 判定 | ポリゴン境界 500 m と進行方向見通しで危険海域に接近警告する | warn_ahead_500, no_warn_abeam_400, no_warn_astern_400, no_warn_ahead_501 |
| `haz-2-caution-enter` | direct | hazard-area-warning | 判定 | 注意海域ポリゴンに入ったら注意喚起する | caution_on_enter, no_caution_before_enter |
| `haz-3-methods` | direct | hazard-area-warning | 判定 | 接近警告と進入注意に音・振動・強調表示を用いる | hazard_shows_type_red, caution_shows_type_warm, mute_keeps_hazard_display |
| `haz-3-mute-keeps-display` | direct | hazard-area-warning | 判定 | 警告停止後も接近が続く間は表示を続ける | mute_keeps_hazard_display |
| `haz-3-warn-sound` | direct | hazard-area-warning | 判定 | 接近中は継続して音と振動を併用する | warn_ahead_500 |
| `haz-3-warn-display` | direct | hazard-area-warning | データ | 危険種類と赤系強調を表示する | hazard_shows_type_red |
| `haz-3-caution-sound` | direct | hazard-area-warning | 判定 | 注意は一度音と振動 | caution_on_enter |
| `haz-3-caution-display` | direct | hazard-area-warning | データ | 注意種類と橙黄系強調を表示する | caution_shows_type_warm |
| `haz-5-show-outage` | direct | hazard-area-warning | 判定 | 3 回または 9 秒で途絶を表示する | outage_unless_preloaded |
| `haz-5-preloaded-ok` | direct | hazard-area-warning | 判定 | 先読みカバレッジ内では途絶表示を省略できる | outage_unless_preloaded |
| `iss-3-terms-g` | derived | hazard-area-warning | 判定 | catalog_incomplete で網羅でない旨を示す | なし |
| `haz-1-warn-500` | derived | hazard-area-warning | 判定 | 境界距離 500 m と最近境界点の進行方向射影が正で警告する | warn_ahead_500, no_warn_abeam_400, no_warn_astern_400 |
| `haz-1-warn-500` | derived | hazard-area-warning | 既決制約 | 進行方向は GPS の heading_deg を使う。1.0 ノット未満は境界 500 m 以内で警告する | warn_ahead_500 |
| `haz-2-caution-enter` | derived | hazard-area-warning | 判定 | 注意海域の境界上も進入とみなす | caution_on_enter |
| `haz-5-preloaded-ok` | derived | hazard-area-warning | 判定 | 先読み例外は自船と 500 m 見通し先がカバレッジ内のとき | outage_unless_preloaded |

## 他船接近警告（条項から仕様）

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
| `prox-7-id` | direct | proximity-warning | データ | 識別子欄は航海仮名とする | payload_fields |
| `prox-7-latlon` | direct | proximity-warning | データ | 緯度経度を暗号文で運ぶ | payload_fields, admin_cannot_read |
| `prox-7-acquired-at` | direct | proximity-warning | データ | 取得時刻は暗号文に残す | payload_fields |
| `prox-7-speed-heading` | direct | proximity-warning | データ | 速さと向きを暗号文に載せる | payload_fields, display_1000 |
| `prox-8a-show-outage` | direct | proximity-warning | 判定 | 3 回または 9 秒で途絶とする | own_outage |
| `prox-8a-hide-or-mark` | direct | proximity-warning | 判定 | 途絶時は他船を隠すか信頼できないと示す | own_outage |
| `prox-8b-peer-stale` | direct | proximity-warning | 判定 | 9 秒未更新は信頼しない | peer_stale |
| `iss-2-personal-def` | derived | proximity-warning | 中継契約 | 管理者観測に緯度経度と船名を出さない | admin_cannot_read |
| `iss-3-terms-f` | derived | proximity-warning | 中継契約 | 位置配信を前提に、中継は平文の緯度経度と船名を持たない | admin_cannot_read |
| `iss-5-store-desirable` | derived | proximity-warning | 蓄積 | 暗号文を 183 日残す。保全した航海は残す | [tests/test_vault.py](../tests/test_vault.py) |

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
| `haz-1-warn-500` | covered | hazard-area-warning |
| `haz-2-caution-enter` | covered | hazard-area-warning |
| `haz-3-methods` | covered | hazard-area-warning |
| `haz-3-mute-keeps-display` | covered | hazard-area-warning |
| `haz-3-warn-sound` | partial | hazard-area-warning |
| `haz-3-warn-display` | partial | hazard-area-warning |
| `haz-3-caution-sound` | partial | hazard-area-warning |
| `haz-3-caution-display` | partial | hazard-area-warning |
| `haz-5-show-outage` | covered | hazard-area-warning |
| `haz-5-preloaded-ok` | covered | hazard-area-warning |
| `iss-2-personal-def` | partial | proximity-warning |
| `iss-3-terms-f` | partial | proximity-warning |
| `iss-3-terms-g` | partial | hazard-area-warning |
| `iss-5-store-desirable` | partial | proximity-warning |

## 未仕様

未仕様の条項は 44 件である。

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
| `haz-4-collect-hazard` | unspecified |
| `haz-4-collect-caution` | unspecified |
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
| `iss-4-map-tos` | unspecified |
| `iss-4-chart-permit` | unspecified |

