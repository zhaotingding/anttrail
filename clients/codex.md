# Codex

收到安装请求时先走[默认完整安装](../INSTALL.md)。下列步骤用于检查路径和手动接入。单独验证一个技能不能代替完整安装验收。

## 放到哪里

| 作用域 | 规则 | Skill 父目录 |
| --- | --- | --- |
| 个人 | [Codex home](https://developers.openai.com/codex/guides/agents-md/) 下的 `AGENTS.md`。默认 `~/.codex/AGENTS.md`，自定义 `CODEX_HOME` 时使用该位置 | [官方指南](https://developers.openai.com/codex/skills/)列出 `~/.agents/skills/` |
| 项目 | 项目根 `AGENTS.md`，有子目录约定时按实际 cwd 加载 | 项目 `.agents/skills/` |

先查看当前配置中的 `AGENTS.override.md` 和 Skill 目录，选一个有效位置。Windows 安装方法见[共用步骤](README.md)。个人规则示例：

```powershell
$codexRoot = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $env:USERPROFILE '.codex' }
$rulePath = Join-Path $codexRoot 'AGENTS.md'
$destination = Join-Path $env:USERPROFILE '.agents/skills'
```

先接入一项，用 `codex debug prompt-input` 在新会话对应的目录核对技能名和路径。若输出使用 `r0` 等别名，结合 `Skill roots` 还原真实路径。只在本地查看，勿发布整份上下文。未发现时将 `$destination` 改为 `Join-Path $codexRoot 'skills'` 再验证，不保留两个生效的同名入口。

2026-12-13，Windows CLI 0.177.1 在独立进程设置临时 `HOME`、`USERPROFILE` 和 `CODEX_HOME` 后，三处使用不同测试技能。只发现 `CODEX_HOME/skills` 和项目 `.agents/skills` 两项，未发现临时家目录那一项。真实用户环境中亦已核对 `CODEX_HOME/skills` 可见。该隔离结果不能排除 Windows 通过其他渠道解析实际家目录。

## 项目写回权限

在 [`workspace-write` 沙箱](https://learn.chatgpt.com/docs/agent-approvals-security)中，项目的 `.agents` 目录可能受只读保护。能修改普通文件或根 `AGENTS.md`，仍可能写不了 Skill。交互会话中根据实际目标核准本次写入。使用 `codex exec` 时，若已选用[自动审批](https://learn.chatgpt.com/docs/developer-commands?surface=cli)，可通过 `--approve-for-me` 交给客户端审查。未接通审批的非交互会话可能直接拒绝请求。

先看项目磁盘上是否生成了索引和正文，再检查工具事件。在 Windows CLI 0.177.1 的隔离演练中，写入被拒时 `codex exec` 仍以 0 退出，`file_change` 的状态为 `failed`。单独将受保护目录的子目录加入 `--add-dir` 还触发了该机 Windows 沙箱的启动错误。保留原审批边界，按实际受阻路径处理。

## 在项目中验证

用[首页冷启动演练](../README.md#用两个客户端接力)验证生成和更新。也可以在[预置小报](../examples/demo-project/)的独立副本中直接验证读取正文与字段参考。支持诊断的 CLI 可在该目录运行 `codex debug prompt-input`，在本地核对技能名称、路径、项目约定和客户端实际提供的描述。若输入只列技能名和路径，继续核对根索引、文件读取记录和最终回答。

2026-12-12，Windows CLI 0.177.1 的独立会话在隔离副本中验证了首页三轮。前两轮用 `--approve-for-me`，生成 `weekly-report` 及索引，再原位更新。只读新会话读取新版正文后按团队顺序、单位与新标注回答。同一问题和数据，去掉项目索引与 Skill 的对照会话按输入顺序给出毫秒值，未给出新标注。另一次临时改用毫秒的请求未改变项目知识。

同日与其他客户端轮换做[小报盲测](../README.md#跨客户端盲测记录)。在本机用户临时目录中，只读沙箱曾无法访问测试副本。把同一组输入放到沙箱可读的独立目录、保持只读后，新会话成功读取更新后的 Skill 和原始数据。先核实目录可读，避免将权限错误计为选用失败。

较早版本在 Windows 的 Codex CLI `0.171.0-alpha.13.2` 用隔离配置实测。把六个公开 Skill 联接到临时 `CODEX_HOME/skills` 后，六个条目的描述与真实目标、示例项目 Skill、全局和项目规则正文都进入原生输入。只在临时用户目录的 `.agents/skills` 放置联接时，该隔离试验只列出了项目 Skill。不同 Windows 用户目录解析与版本按使用者当前客户端复核。

[官方全局与项目规则](https://learn.chatgpt.com/docs/agent-configuration/agents-md) · [官方本地 Skill 发现位置](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)
