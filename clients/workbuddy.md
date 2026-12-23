# WorkBuddy

默认按[安装指南](../INSTALL.md)完整安装。安装器已包含本页的补充规则，以下手动步骤用于多端共享或排查缺失入口。

Windows 桌面的用户规则和项目工作区是两处入口。先确定实际打开的项目，再安装所选 Skill。旧版本在个性化字段中保存过较长的提示，用户规则入口可用时只需保留客户端自己的简短补充。

## 个人规则与 Skill

Windows 桌面端可用 `~/.workbuddy/rules/shared-global.md` 接入全局正文。个人 Skill 在 `~/.workbuddy/skills/<name>/` 下逐项接入。从 AntTrail 仓库根按[共用步骤](README.md)选择文件和目录。

```powershell
$rulePath = Join-Path $env:USERPROFILE '.workbuddy/rules/shared-global.md'
$destination = Join-Path $env:USERPROFILE '.workbuddy/skills'
```

**建议同时安装[项目知识补充规则](workbuddy-project.md)。** 桌面盲测早期出现过漏写和只写私有记忆，最终测试使用了该文件的当时版本。先接入 `project-knowledge-maintenance`。目标已存在时仅合并所需条款，保留个人设置。新入口可在仓库根执行以下命令。

```powershell
$extra = Join-Path $env:USERPROFILE '.workbuddy/rules/task-knowledge.md'
[IO.Directory]::CreateDirectory((Split-Path -Parent $extra)) | Out-Null
[IO.File]::Copy((Resolve-Path -LiteralPath './clients/workbuddy-project.md').Path, $extra, $false)
```

另开任务核对全局约定、补充规则及维护技能的实际读取，再到业务项目中检查写回。仅在私有记忆中找到口径不能证明跨端可用。

## 工作区和接力示例

官方项目指南列出 `.codebuddy/skills/` 与 `.codebuddy/rules/`，并说明与项目 `AGENTS.md` 的兼容关系。部分桌面版本还有 `.workbuddy/skills/` 的目录展示入口。团队提交的是 `.agents/skills/` 下的项目正文；本地按实际发现结果补入口。先在一个示例工作区试，不替换整个已有技能目录。

先试根索引能否直接定位 `.agents/skills/`。需要补入口时，先看当前版本的发现目录。下例采用 Windows 桌面 5.12.3 实测的 `.workbuddy/skills/`。若宿主采用官方项目目录，将最后一行改为 `.codebuddy/skills`。只选一个。在首页第一轮后执行，使用预置示例时，将 `$demo` 指向独立副本。

```powershell
$skills = @(Get-ChildItem -LiteralPath (Join-Path $demo '.agents/skills') -Directory -ErrorAction Stop |
    Where-Object { Test-Path -LiteralPath (Join-Path $_.FullName 'SKILL.md') -PathType Leaf })
if ($skills.Count -ne 1) { throw 'Check the project index and select one skill directory.' }
& (Join-Path $anttrail 'clients/link-skill.ps1') -Source $skills[0].FullName -Destination (Join-Path $demo '.workbuddy/skills')
```

在桌面新任务中核对实际生成的名称。第二轮检查工具记录，确认每处改动只写项目原件一次。两个入口都显示新版仍可能发生重复编辑。第三轮换新会话检查读取和回答。

## 验证范围

2026-12-12，Windows 桌面 5.12.3 的 DeepSeek-V4.1-Flash 在[小报盲测](../README.md#跨客户端盲测记录)中创建了项目 Skill 和根索引。更新另一客户端生成的规则时，仅对 `.agents/skills/` 原件执行一次 Edit，再从 `.workbuddy/skills/` 联接回读。第三组只靠根索引读到更新后的正文。

此前相同类型任务曾漏写、只写入私有记忆或把答案写进描述。最终验证启用了上面的补充规则，样本不足以证明能稳定触发。创建时模型还违反了只用文件工具的要求，调用过一次 Bash 列目录，且未从根索引回读。重要操作应使用宿主权限控制。

2026-12-12 在 Windows WorkBuddy 5.12.3 随附 CLI 2.181.0 中，使用隔离配置和本机回环模拟模型，确认全局约定、项目索引与技能目录进入请求。按上面的命令接入 Codex 实际生成的 `weekly-report` 后，初始请求只包含任务描述，调用 `Read` 后才读到“计时下限”。预置示例也分别读到了正文和字段参考。这里验证的是文件接力与按需读取，工具选择由模拟模型指定。

Windows 桌面 5.9.3 的历史实测覆盖了用户全局规则进入请求、个人与项目 Skill 的读取，以及部分场景的短链接点击。新版链接的点击显示未复核。

2026-11-26 在 5.11.3 随附的原生 CLI 2.176.0 与隔离项目中核对到示例的实际目录、名称和描述进入 `<available_skills>`。另一次受控试验用本机回环的模拟模型驱动 CLI 的 `Read` 与 `Edit`。CLI 读了示例 Skill、字段约定和真实 Python 执行产生的输出，只把验证过的口径写回该项目参考。随后新上下文的 Codex Agent 从同一文件找到新增经验，运行小报并给出正确结论。这项试验验证了两端的文件交接。模拟模型的工具选择不作为桌面模型自动选用 Skill 的证据。

[WorkBuddy 官方项目入口](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Project) · [技能管理](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)
