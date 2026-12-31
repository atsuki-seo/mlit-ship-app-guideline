# 導出要求

この文書は規範 Profile がガイドラインから導いた要求の記録である。引用本文は [citations/](../citations/) にある。ガイドラインが数値や手順を書いていない項目だけを置く。

| ID | 由来の条項 | 導出要求 | 理由 |
| --- | --- | --- | --- |
| `vault-keep-183d` | `iss-5-store-desirable` | 暗号文を 183 日残す。保全した航海は残す | ガイドラインは一定期間とだけ書く |
| `admin-blind-details` | `iss-2-personal-def`, `iss-3-terms-f` | 管理者観測に緯度経度と船名を出さない | 個人情報の定義と利用規約 F は秘匿手順を書いていない |
| `pseudonym-as-id` | `prox-7-id` | 識別子欄は航海仮名とする | ガイドラインは識別子の作り方を書いていない |
| `receive-time-stale` | `prox-8b-peer-stale` | 9 秒判定は受信時刻を使う | ガイドラインは更新の時計を書いていない |
| `nine-cell-subscribe` | `prox-3-display-1000` | 自セルと隣接を含む最大 9 セルを購読する | ガイドラインは中継セルの切り方を書いていない |
| `haz-heading-lookahead-boundary` | `haz-1-warn-500` | 境界距離 500 m と最近境界点の進行方向射影が正で警告する | 図は半径円でもコリドルでもない |
| `haz-heading-gps` | `haz-1-warn-500` | 進行方向は GPS の `heading_deg` を使う | 2 点計算は針路誤差が大きい |
| `haz-slow-fallback-radius` | `haz-1-warn-500` | 1.0 ノット未満は見通しなしで境界 500 m 以内を警告する | ガイドラインは低速時の見通しを書いていない |
| `haz-polygon-boundary-not-centroid` | `haz-1-warn-500` | 距離はポリゴン境界まで。重心距離は使わない | 図は島の外形である |
| `haz-caution-boundary-inclusive` | `haz-2-caution-enter` | 境界上も進入とみなす | inclusive でなければ境界で取りこぼす |
| `haz-preload-lookahead` | `haz-5-preloaded-ok` | 先読み例外は自船と 500 m 見通し先がカバレッジ内のとき | 先読みだけでは途絶省略の根拠が弱い |
| `haz-catalog-incomplete` | `iss-3-terms-g` | `catalog_incomplete` で網羅でない旨を示す | 利用規約 G は端末表示手順を書いていない |
