# 導出要求

この文書は規範 Profile がガイドラインから導いた要求の記録である。引用本文は `citations/` にある。ガイドラインが数値や手順を書いていない項目だけを置く。

| ID | 由来の条項 | 導出要求 | 理由 |
| --- | --- | --- | --- |
| `vault-keep-183d` | `iss-5-store-desirable` | 暗号文を 183 日残す。保全した航海は残す | ガイドラインは一定期間とだけ書く |
| `admin-blind-details` | `iss-2-personal-def`, `iss-3-terms-f` | 管理者観測に緯度経度と船名を出さない | 個人情報の定義と利用規約 F は秘匿手順を書いていない |
| `pseudonym-as-id` | `prox-7-id` | ⑦の ID は航海仮名とする | ガイドラインは識別子の作り方を書いていない |
| `receive-time-stale` | `prox-8b-peer-stale` | 9 秒判定は受信時刻を使う | ガイドラインは更新の時計を書いていない |
| `nine-cell-subscribe` | `prox-3-display-1000` | 自セルと隣接を含む最大 9 セルを購読する | ガイドラインは中継セルの切り方を書いていない |
