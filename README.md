# 他船接近警告の仕様リポジトリ

判定方法Aによる他船接近警告を、読者が実装できる規範仕様として置く。入口はこの文書である。規範本文は `spec/proximity-warning.md` である。

## 仕様

規範のものは次である。

- `spec/proximity-warning.md` 実装できる規範本文。既決制約と追跡を含む
- `citations/guideline.md` ガイドライン本文の引用。解釈は書かない
- `citations/mlit-guideline.pdf` 国土交通省が公開したガイドライン正本。加工していない
- `formal/` TLA+ と ProVerif
- `src/proximity_warn/` 実行可能仕様と参照実装
- `tests/` 適合試験

参考のものは次である。

- `docs/experiments.md` 実験結果
- `docs/open-preferences.md` 好みの記録
- `docs/out-of-conformance.md` 合格範囲の外
- 判断の作業記録は公開候補に置かない

ガイドライン本文の引用と、このリポジトリの解釈は分けてある。

## 範囲

対象は判定方法Aの判定、通信、途絶、秘匿、蓄積、メモリ中継、Firestore エミュレータである。

対象外は画面、音、振動、本番 Firestore、判定方法B、AIS である。

## 実装状況

参照実装は `src/proximity_warn/` にある。メモリ中継と Firestore エミュレータの適合は、同じ `SCENARIOS` で見る。形式仕様、壊した変種、シミュレーション件数の再現は `scripts/verify.sh` で再実行する。

## 免責

このリポジトリは国土交通省の公式仕様ではない。ガイドライン本文の正本は海事局の PDF である。同梱した PDF と抜き出した本文の出典は `NOTICE` にある。ここに書いた要求は、検証のための解釈である。アプリの安全、法令適合、本番運用を保証しない。独自部分のライセンスは CC0 1.0 である。

## 構成

```
README.md
LICENSE
NOTICE
citations/guideline.md
citations/mlit-guideline.pdf
spec/proximity-warning.md
formal/
src/proximity_warn/
tests/
scripts/verify.sh
scripts/experiments.py
scripts/check_repo.py
docs/experiments.md
docs/open-preferences.md
docs/out-of-conformance.md
requirements.txt
pytest.ini
```

## 再実行

Firestore エミュレータが `127.0.0.1:8080` で待ち受けていること。`java` と `proverif` が PATH にあること。TLC は PATH 上の `tlc` か、環境変数 `TLC_JAR` で渡す `tla2tools.jar` を使う。

```
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
export FIRESTORE_EMULATOR_HOST=127.0.0.1:8080
export TLC_JAR=/path/to/tla2tools.jar
scripts/verify.sh
```

`scripts/verify.sh` は PATH 上の道具を探す。機械固有の `/tmp` やプラグインの置き場は見ない。
