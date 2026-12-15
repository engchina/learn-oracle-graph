# 手を動かして学ぶ Oracle Graph

**こもれび銀行の不正送金を、SQL/PGQ・Graph Studio・RDF でたどる日本語ハンズオン（執筆中）**

> **注意　設計の段階です。** 章はまだありません。構成と規約は [design/](design/README.md) にあります。

## はじめに

架空のネット銀行「こもれび銀行」の金融犯罪対策室に、データ担当として配属された **あなた** が主人公です。室長から届く送金の調査の依頼を、Oracle のグラフの機能で一つずつ解いていきます。口座と送金を表のまま追うと JOIN が何段にも重なる調査を、プロパティ・グラフと SQL/PGQ、Graph Studio、グラフ・アルゴリズム、RDF ナレッジグラフ、生成 AI の順に扱います。

演習データは、Oracle が UPL で公開している bank graph（口座 1,000 件、送金 5,000 件）を土台に、名義・金額・摘要を日本語にし、顧客・端末・国を補ったものです。登場する名前と金額はすべて架空です。

## 本書の使い方

章を順に進めてください。各章の最初の「この章の前提」に、前の章までに作っておくものを名前で書きます。図の赤い枠と番号は、本書で書き加えた注目箇所で、本文の番号と対応しています。

## 本書の環境

[no.1-production-ready-suite](https://github.com/engchina/no.1-production-ready-suite) のスタックが作る Oracle Autonomous AI Database（OCI の大阪リージョン）を使います。詳しくは [design/03-環境と前提.md](design/03-環境と前提.md) にあります。

## ライセンス

演習データの土台にした Oracle のサンプル（[oracle-samples/oracle-graph](https://github.com/oracle-samples/oracle-graph)）は UPL（Universal Permissive License）で公開されています。
