# 手を動かして学ぶ Oracle Graph

**こもれび銀行の不正送金を、SQL/PGQ・Graph Studio・RDF でたどる日本語ハンズオン**

全 26 章です。B5 判の PDF は [book/learn-oracle-graph-ja.pdf](book/learn-oracle-graph-ja.pdf) にあります。手順と結果は、2026 年 12 月に Oracle Autonomous AI Database（26ai）と Graph Studio の実機で確かめたものです。画面の表示や生成 AI の回答は、版や時期によって変わることがあります。構成と規約は [design/](design/README.md) にあります。

## はじめに

架空のネット銀行「こもれび銀行」の金融犯罪対策室に、データ担当として配属された **あなた** が主人公です。室長から届く送金の調査の依頼を、Oracle のグラフの機能で一つずつ解いていきます。口座と送金を表のまま追うと JOIN が何段にも重なる調査を、プロパティ・グラフと SQL/PGQ、Graph Studio、グラフ・アルゴリズム、RDF ナレッジグラフ、生成 AI の順に扱います。

SQL の SELECT と JOIN を読める人に向けて書いています。グラフや RDF を使ったことは前提にしません。

演習データは、Oracle が UPL で公開している bank graph（口座 1,000 件、送金 5,001 件）を土台に、名義・金額・摘要を日本語にし、顧客・端末・国を補ったものです。登場する名前と金額はすべて架空です。

本書を書いたきっかけは、著者自身が Oracle Graph を学ぼうとしたことです。公式ドキュメントやインターネット上の記事を読み進めましたが、どの順番で学べばよいかが分かりにくく、全体を通して学べるものが見当たりませんでした。日本語ではない資料も多く、実際に操作する手順や画面の画像がそろったものは、なかなかありませんでした。

そこで本書は、基礎から応用へと順を追い、全体を体系的に学べる構成にしました。手順は Step ごとに区切り、実際のシステムの画面を載せています。手を動かして一つずつ確かめながら、読者の皆さんがより効率よく学べることを目指しています。

本書の手順は、著者の設計と指示のもとで生成 AI が Oracle Autonomous AI Database の実機を操作し、画面を撮影しながら作成しました。結果は実機で確かめたものだけを載せ、内容は著者が確認しています。

## 本書の使い方

章を順に進めてください。各章の最初の「この章の前提」に、前の章までに作っておくものを名前で書きます。図の赤い枠と番号は、本書で書き加えた注目箇所で、本文の番号と対応しています。

## 本書の環境

Oracle Autonomous AI Database（26ai）を一つ使います。用意するものは第1章の Step 5 に、データベースの用意のしかたは第2章にあります。画面と結果は、OCI の大阪リージョンに [no.1-production-ready-suite](https://github.com/engchina/no.1-production-ready-suite) のスタックで作ったデータベースで確かめました。

## 目次

**第 1 部　環境とデータを用意する**

- [第1章　グラフで調べるとは何かを知る（解説）](course/01-setup/ch01.md)
- [第2章　演習用ユーザーを作り Graph Studio を使えるようにする](course/01-setup/ch02.md)
- [第3章　こもれび銀行のデータを読み込む](course/01-setup/ch03.md)

**第 2 部　SQL/PGQ で送金のつながりをたどる**

- [第4章　表の JOIN で送金をたどってみる](course/02-sql-pgq/ch04.md)
- [第5章　CREATE PROPERTY GRAPH で BANK_GRAPH を作る](course/02-sql-pgq/ch05.md)
- [第6章　GRAPH_TABLE でパターンを書く](course/02-sql-pgq/ch06.md)
- [第7章　可変長の経路で送金の輪を見つける](course/02-sql-pgq/ch07.md)
- [第8章　顧客と端末を加えて共用端末を見つける](course/02-sql-pgq/ch08.md)

**第 3 部　Graph Studio で見る・描く**

- [第9章　Graph Studio を開き、モデラーでグラフを作る](course/03-graph-studio/ch09.md)
- [第10章　ノートブックで照会して描く](course/03-graph-studio/ch10.md)
- [第11章　可視化を調整する](course/03-graph-studio/ch11.md)
- [第12章　ノートブックを共有・書き出す](course/03-graph-studio/ch12.md)

**第 4 部　グラフ・アルゴリズムで疑わしい口座を探す**

- [第13章　グラフをメモリーに読み込む](course/04-algorithms/ch13.md)
- [第14章　PageRank でお金が集まる口座を探す](course/04-algorithms/ch14.md)
- [第15章　コミュニティ検出と連結成分でまとまりを探す](course/04-algorithms/ch15.md)
- [第16章　最短経路で送金の道筋を示す](course/04-algorithms/ch16.md)
- [第17章　グラフの埋め込み（DeepWalk）で似た口座を探す](course/04-algorithms/ch17.md)
- [第18章　結果を表に戻し、Python から照会する](course/04-algorithms/ch18.md)

**第 5 部　RDF ナレッジグラフで規則から推論する**

- [第19章　RDF グラフを作りトリプルを入れる](course/05-rdf/ch19.md)
- [第20章　SPARQL で問い合わせる](course/05-rdf/ch20.md)
- [第21章　AML オントロジーと OWL 2 RL で推論する](course/05-rdf/ch21.md)
- [第22章　表を RDF として見る](course/05-rdf/ch22.md)

**第 6 部　生成 AI とグラフをつなぐ**

- [第23章　Select AI で日本語から照会する](course/06-genai/ch23.md)
- [第24章　ベクトル検索とグラフを組み合わせる](course/06-genai/ch24.md)
- [第25章　DBMS_AI_GRAPHRAG で調査メモから知識グラフを作る](course/06-genai/ch25.md)
- [第26章　AI エージェントにグラフを道具として渡す](course/06-genai/ch26.md)

## ライセンス

演習データの土台にした Oracle のサンプル（[oracle-samples/oracle-graph](https://github.com/oracle-samples/oracle-graph)）は UPL（Universal Permissive License）で公開されています。
