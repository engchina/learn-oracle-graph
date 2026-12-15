# 交接（2026-12-15）

这个仓库是在 learn-private-agent-factory 的会话里建的。在这里开新会话时，先读这份交接，再读 `CLAUDE.md`（作业规则）和 `design/README.md`（设计）。新会话看不到 PAF 那边的会话记忆，需要的内容都写在这里了。

## 现在的状态

- GitHub：engchina/learn-oracle-graph（公开），本地 `E:\workspace\learn-oracle-graph`，origin 用 SSH。
- main 上已有：
  - `design/00〜07`：设计。
  - `tools/`：从 PAF 书拷来改好的工具，包括 publish、check、make_skeleton、fill_results、annotate、chapters。
  - `book/print.css`、`.github/workflows/book.yml`、`CLAUDE.md`、`README.md`（写着执笔中）。
- CI（check、pdf）通过。还没有章节、数据和图。

## tom 已经定下的事（2026-12-15 的提问里）

| 项目 | 决定 |
|---|---|
| 范围 | 属性图／SQL/PGQ、Graph Studio、图算法、RDF 都讲；最后一部讲生成 AI（Select AI、`DBMS_CLOUD_AI_AGENT`、GraphRAG 的思路） |
| 环境 | no.1-production-ready-suite 建的付费 ADB（大阪），和 PAF 书共用。**版本是 26ai（tom 确认过）**。PGX 只用 ADB 内置的（Graph Studio），不讲自建 Graph Server |
| 题材 | 架空的「こもれび銀行」（网上银行）金融犯罪对策室：主角「あなた」是数据担当，室长每章给一个调查的委托，调查员到第6部成为用日语提问的用户 |
| 数据 | 用官方 bank graph，表名、列名、行数、转账的连线都不变，只把内容日语化：名义换成日文假名，金额换成日元，摘要换成日语。用固定种子的 `data/generate.py`（只用标准库）生成 |
| 补充数据 | 照官方 AML 示例的表结构（CUSTOMERS、ACCOUNT_OWNERS、COUNTRIES、DEVICES、LOGINS）给 1,000 个账户生成，并埋入已知答案（环路、资金汇集账户、共用设备、制裁国客户） |
| RDF | 用官方 AML 本体和 OWL 2 RL 推论，加 `rdfs:label@ja` |
| 读者 | 由浅到深：第1〜3部面向 SE，第4部面向分析人员，第5・6部面向开发者 |
| 截图 | Chrome **日文界面**，1568×1177、缩放 1.1（PAF 书用的是英文界面，这里不同） |
| 章数 | 等设计定了再决定；现在只有 6 个部的方案（`design/01-章立て.md`） |

## 调研结果（细节和链接在 `design/06-参考資料.md`）

- **bank graph**：在 oracle-samples/oracle-graph 的 `shared/datasets/bank_graph/data/`，许可是 UPL。
  - `BANK_ACCOUNTS`（ID, NAME, BALANCE）1,000 行，`BANK_TRANSFERS`（TXN_ID, SRC_ACCT_ID, DST_ACCT_ID, DESCRIPTION, AMOUNT）5,001 行（之前写成 5,000，已更正）。
  - Graph Studio 自带的笔记本「Getting Started: BANK_GRAPH」也用这份数据。
  - 有些 LiveLabs 用的是旧版 `BANK_TXNS`，列名是 from_acct_id/to_acct_id。
- **金融犯罪调查示例**：`shared/demos/financial-crime-investigation-agent`，许可是 UPL。
  - 9 张小表，每张 1〜7 行。
  - 包括属性图 `BANK_INVESTIGATION_GRAPH`、RDF `BANK_RISK_KG`（含 AML 本体和 OWL2RL）、Select AI Agent，还有 `.dsnb` 笔记本。
- **不能放进公开仓库的东西**：
  - MovieStream 的表、`moviestream_rdf.nt`、LiveLabs Object Storage 上的 zip 和 `.dsnb`：都没写许可，只能给链接。
  - Oracle 文档的正文（例如 students_graph）：不翻译照搬，用自己的话写。
  - 改过的 UPL 数据要附上原来的 `LICENSE.txt` 和出处。
- **相关 LiveLabs**：循环转账（Graph Studio）、Graphs Made Easy、Get Started with Graph Studio（SH）、MovieStream 推荐、RDF Graphs in Graph Studio。可以参考它们的流程，但数据不搬进仓库。

## 下一步（按顺序）

1. ~~定章立て~~（2026-12-15 完成）：tom 选了标准 24 章，又要求加 graph vector search，之后又加了第4部的 DeepWalk 图嵌入，最终全6部26章。第6部是 Select AI、ベクトル検索とグラフ、`DBMS_AI_GRAPHRAG`、AI エージェント。骨架已用 `make_skeleton.py` 生成到 `course/`。
2. ~~定数据细节、写 `data/generate.py`~~（2026-12-15 完成）：金额 ×100 日元，顾客 900 人（100 人 2 口座），高风险/制裁国用虚构的 XY/XZ，环路用天然环 + 改了金额的高额环。正解在 `data/answers.json` 和 `design/02` 的「埋め込む正解」。官方 CSV 与 LICENSE 在 `data/official/`。
3. 在实机上确认 `design/03-環境と前提.md` 的「実機で確かめること」：
   - 工作负载类型是否支持 Graph Studio。
   - 演习用户的 `GRAPH_DEVELOPER` 角色和 Database Actions 的开通。
   - Graph Studio 计算环境的启动时间和费用。
   - Select AI 能不能调用大阪的 Generative AI。
4. 从第1章开始在实机上操作、截图、写正文。

## 需要 tom 做的

- 登录 OCI 控制台和 ADB（Database Actions、Graph Studio），以及输入密码和 MFA。
- 新建演习用 DB 用户时，ADMIN 的操作由 tom 执行，或者由 tom 批准。
- 不要动 PAF 书在同一个 ADB 里用的用户（AOBA、AOBA_RO、AOBA_KS 等）。

## 在 PAF 那边学到、这里也用得上的经验

- **浏览器**：用 Claude in Chrome（Windows 上的 Chrome），不用 Claude 内置的浏览器。
- **Qiita 写作风格**（以后写介绍文章时用）：
  - 标题格式「【製品名】主題：副題」。
  - 开头写「初めに」，用 note info 写确认时的日期和区域，再「先に結論」用表格。
  - 正文按编号的节写，结尾是「まとめ」和「参考」。
  - 用 engchina 个人账号发，不挂组织（除非 tom 另行指定）。
- **PDF**：本地没有 Noto CJK，不提交本地组的 PDF。要更新时手动运行 Actions 的 book 工作流，选 commit=true。
