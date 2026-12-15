# 演習データ（こもれび銀行）

本書の演習で読み込む CSV です。すべて合成データで、口座名義・顧客・端末・金額・調査メモは架空のものです。

## 作り方

```
python data/generate.py
python data/make_rdf.py
```

標準ライブラリだけを使い、乱数の種を固定しているので、何度実行しても同じファイルができます。埋め込んだ正解は `answers.json` に書き出します（設計は `design/02-シナリオとデータ.md`）。

## ファイル

| ファイル | 行数 | 中身 |
|---|---|---|
| `BANK_ACCOUNTS.csv` | 1,000 | 口座（ID、名義、残高〔円〕） |
| `BANK_TRANSFERS.csv` | 5,001 | 送金（送金元、送金先、摘要、金額〔円〕） |
| `COUNTRIES.csv` | 9 | 国とリスクの区分（XY・XZ は架空の国） |
| `CUSTOMERS.csv` | 900 | 顧客 |
| `ACCOUNT_OWNERS.csv` | 1,000 | 口座と顧客の対応 |
| `DEVICES.csv` | 962 | 端末 |
| `LOGINS.csv` | 5,680 | ログインの履歴 |
| `INVESTIGATION_CASES.csv` | 5 | 調査案件 |
| `CASE_NOTES.csv` | 11 | 調査メモ（日本語の文章） |
| `answers.json` | - | 埋め込んだ正解 |
| `rdf/aml-ontology.nt` | 42 | AML オントロジー（N-Triples、`@ja` のラベル付き）。第19章 |
| `rdf/bank-customers.nt` | 5,718 | 国・顧客・口座のトリプル（N-Triples）。第19章 |

## 出典とライセンス

`BANK_ACCOUNTS.csv` と `BANK_TRANSFERS.csv` は、Oracle の [oracle-samples/oracle-graph](https://github.com/oracle-samples/oracle-graph) の `shared/datasets/bank_graph/data/` にある bank graph のデータを改変したものです。元のファイルと `LICENSE.txt`（Universal Permissive License）を `official/` にそのまま置いています。

改変した点：口座名義を架空のカナの名前に、金額と残高を100倍して円に、摘要（公式ではすべて `transfer`）を日本語にしました。表名・列名・行数・送金の辺（どの口座からどの口座へ）は公式と同じです。高額の輪（3口座・4口座・5口座の輪を一つずつ）だけ、送金の金額を書き換えています。

補うデータの表（`COUNTRIES` から `CASE_NOTES` まで）は、同じリポジトリの `shared/demos/financial-crime-investigation-agent`（UPL）の表の構造にならって、本書のために作りました。口座の表は公式の bank graph に合わせて `BANK_ACCOUNTS` を使います。

`rdf/aml-ontology.nt` は、同じリポジトリの `shared/demos/financial-crime-investigation-agent/scripts/04_create_rdf_graph.sql`（UPL）にある AML オントロジーから、顧客・口座・国に関わるクラスと規則を取り出し、`rdfs:label` に日本語のラベルを足したものです。口座の名義人の性質 `ownedByBusinessCustomer`（法人の名義）は本書で足しました。`rdf/bank-customers.nt` は `make_rdf.py` が CSV から作ります。
