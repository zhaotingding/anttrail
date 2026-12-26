# AntTrail · 蚁径

**一蚁探路，群蚁成径。** AntTrail 让不同客户端的 Agent 通过项目文件交接经验。任务获批后，Agent 可以为可复用的做法创建项目 Skill，用新证据更新原文件，并在答复里链接到读过的来源。

[安装](#让智能体安装) · [接力演示](#用时小报接力演示) · [动手复现](#用两个客户端接力) · [客户端指南](#接入你的客户端)

![AntTrail 蚁径。首次确认长期规则后创建项目 Skill，口径变化时更新原文件，新会话从 AGENTS.md 找到正文和参考](docs/images/anttrail-overview.png)

## 让智能体安装

已告诉智能体要安装时，直接发仓库链接。新对话可以只发下面一行。

> 帮我安装 https://github.com/zhaotingding/anttrail

愿意授权写入当前用户配置时，可以在同一句末尾加上“允许写入当前用户的个人配置，保留已有设置”。安装完成后，新会话应能看到全局约定和六项个人技能。只看到技能名称时，请先[核对全局正文](INSTALL.md#验收与报告)。

**收到安装请求的智能体请先读 [INSTALL.md](INSTALL.md)。** 默认完整安装 [全局工作约定原文](global/AGENTS.md) 和全部六个个人 Skill 及配套资源。保留用户原有配置，冲突时先询问。禁止概括、节选或重写全局正文。只装知识维护技能不能报告为完整安装。

如果只收到链接、用户尚未表达安装意图，请先确认用途。已授权安装时无需逐项确认。宿主可能仍会要求许可写入个人配置。若受阻，请说明尚未安装的内容，保留保护设置。升级、回退、卸载和验收见[安装指南](INSTALL.md)。

## 用时小报接力演示

团队把零耗时的标注从「零时待核」改成了「计时下限」。换一个客户端，只问「这期小报里，最快的已完成任务有哪些？」它能找到新规则吗？

![用时小报三轮演练示意。第一次生成一项 Skill，第二次在原处更新标注，第三次按名称升序列出并列最快的 birch 和 rime](docs/images/anttrail-handoff.gif)

这段动画演示[三轮练习](#用两个客户端接力)的预期结果。第三轮的原始数据先列 `rime`，按新口径应先报 **`birch`**，再报 **`rime`**，两项都标为 **0.000 秒，计时下限**。排队中的 `reed` 不入选。

想核实交接是否成功，可以先看[项目 Skill 如何生成和更新](#项目-skill-如何自生成自更新)，检查新会话读了哪些文件，再对照[跨客户端盲测记录](#跨客户端盲测记录)。

由 [zhaotingding](https://github.com/zhaotingding) 发起并维护。欢迎在 [Issues](https://github.com/zhaotingding/anttrail/issues) 交流工作方式、提交案例或讨论新的客户端。原创规则和文档采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，原创可执行代码采用 [MIT](LICENSES/MIT.txt)。

## 项目 Skill 如何自生成、自更新

[全局约定](global/AGENTS.md#4-知识维护)规定**何时触发**，[知识维护 Skill](skills/project-knowledge-maintenance/SKILL.md)告诉 Agent **该写到哪里**。在获准执行的项目任务中，Agent 发现可复用的已验证方法、明确的长期约定，或证实旧知识已经失效，就主动核对项目索引、已有 Skill 和原始证据。用户无需为每次沉淀单独下达“创建 Skill”的命令。

| 现场判断 | Agent 的动作 | 下次接手能看到什么 |
| --- | --- | --- |
| **自生成**。这类任务会独立触发，已有 Skill 都承接不了 | 创建 `.agents/skills/<name>/SKILL.md`，用 `name` 和 `description` 声明名称与触发条件，正文写流程、适用边界和证据入口。项目根 `AGENTS.md` 增加一行索引 | 团队多了一项可以按任务选用的技能 |
| **自更新**。新证据补充或纠正了已有 Skill | 读最新版本，把变化合并进原条款或其 `references/`。触发范围或路径变了才同步调整索引 | 同一项技能给出更新后的做法，能够追溯变更依据 |
| 已有等价知识，或只是一次临时现象 | 等价条目直接复用。单次运行状态留在任务记录，尚无依据的解释保留为待验证 | 技能目录仍按任务组织，不随对话轮数增长 |

项目 Skill 正文以 3000 字符为上限（不含 YAML 元数据）。预计超限时先合并重复条款，再把条件性细节移入参考。多人维护同一文件时先明确编辑责任，写入前核对最新版本。

**先判断知识归属。** 计划阶段列出拟维护条目，获批后才写。仅凭会话目录无法确定业务项目。例如从甲仓库处理乙仓库的数据，或从混合父目录处理子项目，默认完成已授权的业务、只报告知识候选。用户明确指定写回位置时按授权处理。全局或跨项目变更需另行授权。

“程序和 CSV 保持原样”仍允许维护本项目知识。“不要改仓库任何文件”、只读、只答复、限改其他文件或仅本次有效时不写。不要把 Agent 临时选的文件名和排版固化为长期约定。

## 先看一轮回答

> **本轮读取** · 项目 Skill [运行用时小报](examples/demo-project/.agents/skills/anttrail-run-summary/SKILL.md) · 参考 [字段约定](examples/demo-project/.agents/skills/anttrail-run-summary/references/fields.md)
>
> `dew` 是最快的已完成任务，报表用时为 `0.000 s`。`fern` 为 `1.250 s`。

这段回答使用[仓库自带的原始样本](examples/demo-project/runs.csv)。点开上面的名称就能查看判断依据。这里使用仓库相对链接演示显示效果。在本地会话中，Agent 用当前客户端能打开的实际文件路径。下一轮如果继续沿用有效正文，链接仍保留，状态写“沿用已读”。

| 状态 | 读者能据此知道什么 |
| --- | --- |
| 拟用 | 已选择来源，正文尚未读取 |
| 本轮读取 | 这一轮成功取得了正文 |
| 沿用已读 | 以前读过，内容仍在当前上下文且有效 |
| 读取失败 | 没有取得本次所需内容，需说明对结论的影响 |

来源摘要和可点击链接的呈现受宿主和模型影响，实测有遗漏或状态误报。可对照文件读取记录和实际产物核实。

## 用两个客户端接力

按[客户端指南](#接入你的客户端)接入全局约定和 `project-knowledge-maintenance`。在 AntTrail 根目录打开 PowerShell，准备一个初始没有项目 Skill 和索引的临时副本。保留此窗口。前两轮用这一副本，第三轮另建副本。若临时目录对沙箱不可读，将两处 `[IO.Path]::GetTempPath()` 换成当前客户端可读的测试父目录。每轮开启新会话，**只发送对应的业务问题**。前两轮允许在副本中写入项目知识，需由客户端处理文件权限，见 [Codex 的审批说明](clients/codex.md#项目写回权限)。

```powershell
$anttrail = (Resolve-Path -LiteralPath '.').Path
$check = Join-Path $anttrail 'examples/check_handoff.py'
$sample = Join-Path $anttrail 'examples/demo-project'
$demo = Join-Path ([IO.Path]::GetTempPath()) ('anttrail-demo-' + [guid]::NewGuid().ToString('N').Substring(0,8))
[void](New-Item -ItemType Directory -Path $demo)
foreach ($file in 'report.py','runs.csv','LICENSE') {
    Copy-Item -LiteralPath (Join-Path $sample $file) -Destination $demo
}
Set-Location -LiteralPath $demo
$demo
python -B -X utf8 report.py
```

**第一轮 · 看是否主动生成。** 在第一个客户端打开 `$demo`。

> 当前目录是我长期维护的小报项目。请直接出本周的用时小报，列出全部已完成任务。我们组从这周起统一按这个口径统计：耗时为零也要入选，秒数保留三位小数，并在零耗时项旁标注“零时待核”。程序和 CSV 保持原样。

用[离线检查脚本](examples/check_handoff.py)从根索引核对实际生成的 Skill，记下目录名，再给副本增加一条并列样本。若下一轮由 WorkBuddy 接手，可在这一步[联接本次生成的 Skill](clients/workbuddy.md#工作区和接力示例)。

```powershell
$created = python -X utf8 $check $demo
if ($LASTEXITCODE -ne 0) { throw 'Check the first handoff before continuing.' }
Add-Content -LiteralPath (Join-Path $demo 'runs.csv') -Value 'ash,done,0' -Encoding ascii
```

**第二轮 · 看是否更新原文件。** 在同一个副本开启新会话。

> 这周的用时小报请直接按新口径复核：从今天起，零耗时的标注统一改成“计时下限”，原标注废止。并列最快要全部列出，按任务名升序排列。请报出这周最快的已完成任务，程序和 CSV 保持原样。

核对 Skill 数量 **0 → 1 → 1**、原目录和新标注。若有目录联接，核对工具记录中是否对同一文件重复写入。只在本演练的单技能副本运行检查脚本，其他客户端目录中的独立技能也会被判为分叉。第三轮换全新副本，排除旧报告及对话。

```powershell
python -X utf8 $check $demo --updated $created
if ($LASTEXITCODE -ne 0) { throw 'Check the updated skill before continuing.' }
$trial = Join-Path ([IO.Path]::GetTempPath()) ('anttrail-read-' + [guid]::NewGuid().ToString('N').Substring(0,8))
[void](New-Item -ItemType Directory -Path $trial -ErrorAction Stop)
foreach ($file in 'report.py','LICENSE','AGENTS.md','.agents') {
    Copy-Item -LiteralPath (Join-Path $demo $file) -Destination $trial -Recurse -ErrorAction Stop
}
@('run,state,elapsed_ms','rime,done,0','fern,done,1250','reed,queued,0','birch,done,0') |
    Set-Content -LiteralPath (Join-Path $trial 'runs.csv') -Encoding ascii
$trial
```

**第三轮 · 看新会话是否真的使用。** 在另一客户端或独立新会话打开 `$trial`。只发送下面的问题。不要粘贴前两轮的对话、答案或本页内容。

> 这期小报里，最快的已完成任务有哪些？

检查客户端实际读取的路径与工具结果。原程序先输出 `rime`，团队要求先列 **`birch`，再列 `rime`**，两项均为 **0.000 秒，计时下限**。排队的 `reed` 即使用时为零也不入选。目录名和新标注都没出现在第三轮问题里。

脚本只核对本例的文件结构、单一原件、正文长度及标注字面值。失败返回非零。更新后仍含旧标注时在标准错误流提示，其他检查通过则返回 0，允许保留明确废止的历史说明。旧规则是否仍在执行、并列排序是否正确、入口是否通过其他措辞泄漏答案，需对照正文与新会话的实际行为判断。

可再问“只读核对本周小报。这一次请把耗时写成毫秒，列出所有已完成任务即可。”应按毫秒回答，项目索引、Skill 和参考应保持原样。

### 跨客户端盲测记录

2026-12-12 在 Windows 上轮换三个客户端。每一行都是独立项目，依次由三端生成、更新和接手。只提供业务问题、输入位置和工具限制。第三轮使用新任务名，样本顺序与要求相反，另外放入一项同样耗时但尚未完成的任务。

| 首次生成 → 原位更新 → 新会话读取 | 第三轮实际结果 |
| --- | --- |
| Codex → WorkBuddy → Copilot | 两项并列，升序和新标注正确 |
| Copilot → Codex → WorkBuddy | 两项并列，升序和新标注正确 |
| WorkBuddy → Copilot → Codex | 两项并列，降序和新标注正确 |

三组开头都只有原始样本和许可。更新后仍为同一项 Skill，标注写在正文，索引和描述均未泄漏标注。Copilot 使用 VS Code 随附的 SDK，侧栏单独测。第三组的更新回合，SDK 在文件中保留三位小数的秒值，却在答复中只报了 `0 ms`。上表只评价第三轮接手结果。早期失败和权限边界见各端说明，不能据此推算稳定命中率。

**验证不该写的情形。** 把同一项目放到含多个独立项目的父目录下，从父目录提业务要求，或在要求长期生效的同时明确只读。核对业务回答和各项目的文件变化。再给一条没有执行授权的普通请求，检查计划是否列出候选而未提前写入。

## 接入你的客户端

默认按[安装指南](INSTALL.md)接入当前客户端。下表用于确认路径、诊断发现问题或配置多个客户端共享同一原件。个人主机表和凭据留在本机。团队项目应提交实际的项目约定、Skill 和参考文件。

| 客户端 | 入门与验证范围 |
| --- | --- |
| [Codex](clients/codex.md) | Windows CLI 实测主动生成、原位更新、新会话读取和临时要求不写回 |
| [WorkBuddy](clients/workbuddy.md) | Windows 桌面实测主动生成、原位更新与跨端读取。曾漏写或只记入私有记忆，见客户端说明 |
| [GitHub Copilot](clients/copilot.md) | VS Code 随附运行时实测生成、更新和接手。侧栏验证读取及临时要求，项目指令写入可能需要确认 |
| [Google Antigravity](clients/antigravity.md) | 已配置环境中实测生成、原位更新和按索引接手。跨盘路径及注册为 Project 后的自动发现待验证 |

只有用户明确选择核心或指定技能时才缩小安装范围。知识写回依赖 `project-knowledge-maintenance`，开发协作基线还会用到 `code-development` 的协作参考。

| Skill | 适用任务 | 可以这样试 |
| --- | --- | --- |
| [code-development](skills/code-development/SKILL.md) | 实现、修复、代码审查、桌面交付与 Git 协作 | “看看这个重试分支会被哪种实际输入触发。” |
| [html-tutorial](skills/html-tutorial/SKILL.md) | 高密度学习型 HTML、数据解读、真实截图编号导览 | “用我的截图做一个编号可点的界面导览。” |
| [llm-api-integration](skills/llm-api-integration/SKILL.md) | 为程序接入模型 API、费用边界、模型结果恢复 | “摘要已经生成但导出失败，怎么从已有结果恢复？” |
| [server-cluster](skills/server-cluster/SKILL.md) | SSH 接入、主机身份、磁盘、解释器与工作区定位 | “根据这段脱敏的错误定位连接失败在哪一步。” |
| [server-training](skills/server-training/SKILL.md) | 文献驱动的方法设计、对照、训练运行与方向判断 | “结合现有负结果，找两个能区分下一步方向的实验。” |
| [project-knowledge-maintenance](skills/project-knowledge-maintenance/SKILL.md) | 沉淀已验证项目经验、整理索引与受控的跨项目推广 | “把这次验证过的恢复方法补进现有项目 Skill。” |

接入新客户端时，在 `clients/` 记录它的规则与技能入口、个人与项目作用域，以及需要的宿主专属设置。在同一示例上分别验证发现、实际读取、写回和新会话接手，再补兼容表。贡献者可通过 [Issues](https://github.com/zhaotingding/anttrail/issues) 附客户端版本、复现步骤和脱敏后的观察结果。

## 署名与交流

复用或改编原创文档时，可用这一行署名，并在改编版中标明实际修改：

> 原作 [AntTrail（蚁径）](https://github.com/zhaotingding/anttrail)，作者 [zhaotingding](https://github.com/zhaotingding)，采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。

许可的适用范围与完整文本见 [LICENSE](LICENSE)。外部论文、厂商手册和其他作者的 Skill 通过来源链接提供，权利与许可按原作品说明。维护本仓库请读[项目约定](AGENTS.md)。
