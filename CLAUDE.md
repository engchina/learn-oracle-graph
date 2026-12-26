# 这个仓库的工作规则

日文的 Oracle Graph 动手教材（B5 PDF 版）。设计在 `design/`，开工前先读 `design/README.md`。这些规则是从 learn-private-agent-factory 继承来的，作者 tom 在那里说过的要求同样适用于这里。

## 沟通

- 对 tom 用中文汇报。书的正文、设计文档用日文写。
- 只有 tom 能做的操作（登录、密码、MFA、批准、付费的决定）留给 tom，先把其他能做的 review、完善做完。
- 一件事做完、检查过没有问题，就可以合并到 main，不必逐条再问；tom 明确说要先问的除外。

## 写法

- 按事实客观写。只写在实机上确认过的结果；没试过的，写明没试过。
- 名称沿用设计文档里第一次定下的名字（`design/02-シナリオとデータ.md` 等），不要中途改名。
- 书要能独立读懂：读者手上只有这本书、自己的环境和书里写明怎么拿到的数据。不把 GitHub 仓库、tom 已有的环境、其他项目当成读者已知的前提；用到外部的东西，要写清楚是什么、从哪里拿、是不是必需。
- 设置权限、授予角色、共享对象这类步骤不能漏写（读者照做时缺了就走不通）。
- 后面的章节或文档要用到的画面，当场就截图。
- 不写章末练习（课题和解答）。

## 机密和截图

- 正文、设计文档、提交信息、Qiita 等公开的文字里，不写 IP 地址、OCID、主机名、密码、API 密钥、Token。`tools/check.py` 会在 CI 里检查。
- 截图里要打码：主机名和 URL 里的固有主机、OCID、密钥、指纹、Object Storage 命名空间、租户名、真实的用户名和邮箱。
- 截图环境的 IP、账号只是用来操作和截图的，不写进书里。

## 环境

- 用 no.1-production-ready-suite 建的 Autonomous AI Database（和 learn-private-agent-factory 共用）。不要动 PAF 书用的用户和对象（AOBA、AOBA_RO、AOBA_KS 等）。
- 没有 tom 明确同意，不删除任何环境资源：不做堆栈的 Destroy，不 DROP USER，不删 API 密钥。
- 只为截图打开的表单，截完就取消，不保存。
- 浏览器用 Windows 上的 Chrome，不用 Claude 内置的浏览器。截图用专用的 Chrome（CDP 端口 9333）+ `tools/shoot.py`，不用 Claude in Chrome 的截图（会缩小，还会带上调试提示条）。

## 构建

- 本地没有 Noto CJK 字体，不提交本地组的 PDF。要更新 `book/` 的 PDF 时，手动运行 Actions 的 book 工作流，并选 commit=true。
- 部的名称和目录要在三处保持一致：`design/01-章立て.md`、`tools/publish.py` 的 `PARTS`/`PART_NOTES`、`tools/make_skeleton.py` 的 `PART_DIRS`。
