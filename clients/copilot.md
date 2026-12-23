# GitHub Copilot

默认按[安装指南](../INSTALL.md)接入全部六项和全局正文。以下两份兼容指令仅作补充，不能代替全局约定。

先确认使用的是 VS Code 中的哪种会话宿主，还是独立 Copilot CLI。它们可使用同一批项目 Skill，个人指令的发现方式随版本与宿主变化。

## 个人与项目 Skill

当前官方入口包括 `~/.copilot/skills/` 或 `~/.agents/skills/`。若 Codex 和当前 Copilot 都已识别后者，可共用一次安装。项目 `.agents/skills/` 可随 Git 提交，Copilot 也支持 `.github/skills/`。保留一个可发现的同名来源。独立安装到 Copilot 的示例目标如下，命令见[共用步骤](README.md)。

```powershell
$destination = Join-Path $env:USERPROFILE '.copilot/skills'
$rulePath = Join-Path $env:USERPROFILE '.copilot/copilot-instructions.md'
```

## 规则入口

- 作为团队约定，把项目正文保存在仓库 `AGENTS.md`。也可按团队已有机制使用 `.github/copilot-instructions.md`，就近定位同一份项目知识。
- 已配置的 Windows Copilot 环境用 `~/.copilot/copilot-instructions.md` 接入共享全局正文。先核对宿主实际发现的个人入口，再按[共用步骤](README.md)选择文件链接或副本。
- 当前 VS Code 的 Copilot harness 支持 `~/.copilot/instructions/*.instructions.md`。较早的 Local 宿主曾使用 VS Code 用户 profile 下的 `instructions/*.instructions.md`。额外目录可能由编辑器转发，独立 CLI 与桌面会话须分别核对。

## 避免每轮申请读取全局文件

用新会话检查宿主实际注入的个人指令。已有完整约定时，直接使用该入口。若旧指令强制每轮另读全局文件，先向用户说明冲突，获准后再清理。若宿主只接受带 `applyTo` 的个人指令，保留所需元数据和个人补充，接入完整正文并注明上游版本。

侧栏实测还启用了 VS Code 用户 profile 的两份兼容指令，未做移除对照，不能推断所有安装都需要。只有在宿主已注入全局正文、仍反复请求读取或缺少摘要时，才在[当前宿主的指令目录](https://code.visualstudio.com/docs/agent-customization/custom-instructions)按需合并下列最小示例。不要在两个搜索位置重复安装。

`shared-global.instructions.md`

```markdown
---
applyTo: "**"
---
直接使用宿主已注入的全局约定，不为确认加载而重复打开家目录文件。正文缺失时说明。
```

`skill-summary.instructions.md`

```markdown
---
applyTo: "**"
---
每轮开场简述目标、来源和约束。个人与项目 Skill 及参考均列真实名称、链接与读取状态。
首次或新增显示短路径，后续保留名称链接。未使用时注明，不为展示读取文件。
```

在独立项目连续问两轮业务问题，再换新会话做[接力演练](../README.md#用两个客户端接力)。核对全局约定确实生效、没有重复申请、项目正文仍可读。工作区外资料的访问保留原权限。侧栏和 SDK 各自验收。

2026-12-12，Windows VS Code 1.150.0 随附的 Copilot SDK 在隔离副本内按业务要求自动生成和修订项目 Skill，冷启动读取了其他客户端的更新。SDK 限定了测试目录及可用工具。较早一版有漏写，测试工具也曾拒绝生成额外的小报文件。

同日侧栏 GPT-6.2 Sol 连续两轮使用项目规则，没有再申请读取家目录全局文件。另一个新项目触发了敏感文件编辑确认，侧栏写入未验收。保留该保护。

[Copilot 官方 Skill 位置](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills) · [VS Code 宿主与迁移](https://code.visualstudio.com/docs/agent-customization/migrate-customizations)
