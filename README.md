<h1 align="center">スマートフォンを活用した小型船舶の事故防止アプリ 実装仕様</h1>

<p align="center"><a href="https://www.mlit.go.jp/common/001176064.pdf">小型船舶の事故防止アプリ向けのガイドライン（出典：国土交通省）</a>を実装仕様として具体化するためのリポジトリ</p>

<div align="center">

| 他船接近警告 | 危険海域警告 |
| :---: | :---: |
| <img src="citations/figures/proximity-warning.png" alt="他船接近警告" width="200" /> | <img src="citations/figures/hazard-area-warning.png" alt="危険海域警告" width="200" /> |

| 航行支援情報提供 | 航海前情報提供 |
| :---: | :---: |
| <img src="citations/figures/navigation-support.png" alt="航行支援情報提供" width="200" /> | <img src="citations/figures/pre-voyage-info.png" alt="航海前情報提供" width="200" /> |

| その他情報提供 | 緊急連絡 |
| :---: | :---: |
| <img src="citations/figures/other-info.png" alt="その他情報提供" width="200" /> | <img src="citations/figures/emergency-contact.png" alt="緊急連絡" width="200" /> |

</div>

## Audience

このリポジトリの読者は、ガイドライン PDF を読んだ実装者である。

## Assumptions

データ配信は Firebase と GCP を使う前提としている。このリポジトリの Python 参照実装と Firestore エミュレータは、その前提を検証するためのものである。

## Spec

現状定義している仕様は以下の通りである。

- [他船接近警告 Profile](spec/proximity-warning.md)
- [危険海域警告 Profile](spec/hazard-area-warning.md)

## Repository

公開文書と検証用コードの置き場は次のとおりである。

- `citations/` はガイドライン PDF、条項索引、現行 Profile が使う抜き出し。[同梱 PDF](citations/mlit-guideline.pdf)、[条項索引](citations/clauses.md)、[抜き出し](citations/guideline.md)
- `spec/` は定義している仕様を置く。[条項追跡](spec/trace.md)、[導出要求](spec/decisions.md)
- `docs/` は実験記録と好みの記録を置く。[実験記録](docs/experiments.md)、[好みの記録](docs/open-preferences.md)
- `formal/` は TLA+ と ProVerif の形式仕様を置く。
- `src/` は実行可能仕様 `proximity_spec/` と参照実装 `proximity_warn/` を置く。
- `tests/` は Profile の適合試験を置く。[他船接近の適合試験](tests/test_conformance.py)、[危険海域の適合試験](tests/test_hazard_scenarios.py)
- `scripts/` は台帳生成、リポジトリ検査、検証を置く。

## License

独自部分は CC0 1.0 である。本文は [LICENSE](LICENSE) にある。ガイドライン PDF、抜き出した本文、抜き出した図は CC0 の対象外である。詳細は [NOTICE](NOTICE) にある。

## Attribution

このリポジトリは国土交通省の公式仕様ではない。出典は国土交通省海事局「船舶におけるスマートフォンアプリ活用のためのガイドライン」平成29年3月である。次の掲載ページと PDF は国土交通省ウェブサイトへのリンクである。

- 掲載ページ: https://www.mlit.go.jp/maritime/maritime_tk6_000019.html
- PDF: https://www.mlit.go.jp/common/001176064.pdf
