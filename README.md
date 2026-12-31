<h1 align="center">他船接近警告の仕様リポジトリ</h1>

<p align="center">判定方法Aによる他船接近警告の規範仕様。規範本文は <a href="spec/proximity-warning.md">spec/proximity-warning.md</a> である。</p>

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

## Scope

対象は判定方法Aの判定、通信、途絶、秘匿、蓄積、メモリ中継、Firestore エミュレータである。

対象外は画面、音、振動、本番 Firestore、判定方法B、AIS である。

## Spec

規範は次である。

- [spec/proximity-warning.md](spec/proximity-warning.md)
- [citations/guideline.md](citations/guideline.md)
- [citations/mlit-guideline.pdf](citations/mlit-guideline.pdf)

参考は次である。

- [docs/experiments.md](docs/experiments.md)
- [docs/open-preferences.md](docs/open-preferences.md)
- [docs/out-of-conformance.md](docs/out-of-conformance.md)

## Quick Start

Firestore エミュレータが `127.0.0.1:8080` で待ち受けていること。`java` と `proverif` が PATH にあること。TLC は PATH 上の `tlc` か、環境変数 `TLC_JAR` で渡す `tla2tools.jar` を使う。

```
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
export FIRESTORE_EMULATOR_HOST=127.0.0.1:8080
export TLC_JAR=/path/to/tla2tools.jar
scripts/verify.sh
```

## License

独自部分は CC0 1.0 である。本文は [LICENSE](LICENSE) にある。ガイドライン PDF、抜き出した本文、抜き出した図は CC0 の対象外である。詳細は [NOTICE](NOTICE) にある。

## Disclaimer

このリポジトリは国土交通省の公式仕様ではない。アプリの安全、法令適合、本番運用を保証しない。

## Attribution

出典は国土交通省海事局「船舶におけるスマートフォンアプリ活用のためのガイドライン」平成29年3月である。次の掲載ページと PDF は国土交通省ウェブサイトへのリンクである。

- 掲載ページ: [https://www.mlit.go.jp/maritime/maritime_tk6_000019.html](https://www.mlit.go.jp/maritime/maritime_tk6_000019.html)
- PDF: [https://www.mlit.go.jp/common/001176064.pdf](https://www.mlit.go.jp/common/001176064.pdf)

上部の図は、同梱 PDF の「２．スマートフォンアプリに期待される機能」から抜き出したものである。
