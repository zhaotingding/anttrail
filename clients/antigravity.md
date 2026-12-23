# Google Antigravity

默认按[安装指南](../INSTALL.md)接入完整全局正文和六项技能。已有共享原件时可使用本页的原生引用，避免重复安装。

**Windows 验证范围。** 2026-12-02 的 2.37.0 接入记录使用 `~/` 引用全局规则，`skills.json` 使用同卷绝对路径。2026-12-18 的 2.42.0 独立审查在已有个人配置下验证了项目 Skill 的生成、原位更新和新会话按索引接手。跨盘路径和注册为 Project 后的技能自动发现尚未实测。

## 安装位置

| 作用域 | 一种官方规则入口 | Skill 目录 |
| --- | --- | --- |
| 个人 | `~/.gemini/AGENTS.md` | `~/.gemini/config/skills/<name>/` |
| 工作区 | 项目根 `AGENTS.md` | `.agents/skills/<name>/` |

**直接打开业务项目根。** [默认发现](https://antigravity.google/docs/customization-discovery/)从工作区目录向上查到仓库根，不向下搜索各子项目。打开混合父目录时，即使能读到子项目代码，也不能据此假定它的规则已加载。显式清单可额外指定位置。

## 推荐使用原生引用和清单

先检查已有的 `GEMINI.md` 或 `AGENTS.md`，保留个人补充，避免重复引入。以下示例假设仓库位于家目录下的 `~/anttrail`，请按实际位置调整。

在 `~/.gemini/AGENTS.md` 加入一行[内联引用](https://antigravity.google/docs/rules/)，无需建立系统链接。

```text
@[AntTrail 全局约定](~/anttrail/global/AGENTS.md)
```

相对路径从引用文件所在目录解析。在 App 的 `Customizations → Installed → Skills & Rules` 中筛选 `Rules`，预览全局规则，确认可见《全局工作约定》正文。若只看到引用行，请核对路径，改用 `~/`、相对路径或[共用步骤](README.md)中的副本方案。

在 `~/.gemini/config/skills.json` 的 `entries` 中合并技能目录。[清单路径](https://antigravity.google/docs/customization-discovery/)支持绝对路径和 `~/`。下例只从该目录引入 AntTrail 六项技能，其他入口仍然有效。若当前版本未展开 `~/`，请将 `path` 换成实际的同卷绝对路径。

```json
{
  "entries": [
    {
      "path": "~/anttrail/skills",
      "include_only": [
        "code-development", "html-tutorial", "llm-api-integration",
        "project-knowledge-maintenance", "server-cluster", "server-training"
      ]
    }
  ]
}
```

若当前宿主不支持上述配置，Windows 下可改用[共用步骤](README.md)接入。已生效的同名入口不重复安装。

```powershell
$rulePath = Join-Path $env:USERPROFILE '.gemini/AGENTS.md'
$destination = Join-Path $env:USERPROFILE '.gemini/config/skills'
```

## 首次实机验收

1. 核对全局规则展开结果和个人技能列表。检查项目自动发现时，把[预置小报](../examples/demo-project/)的独立副本注册为 Project，核对 `anttrail-run-summary` 是否出现在原生列表。测试[首次生成](../README.md#用两个客户端接力)时另用无索引、无技能的副本。
2. 在新会话给出首页的自然问题，查看实际选择、读取和链接。点击 Skill 名称，再打开字段参考，核对目标确属同一份项目知识。
3. 对已批准的项目经验运行写回演练，然后用另一客户端检查它。若使用原生 `/learn`，核对提议的文本、目的地与作用域后再批准。跨项目规则的更新仍需具体授权。
4. 只将实际走通的层级记入兼容记录，如实留下入口、版本、链接显示或选用方面的差异。

[官方规则路径](https://antigravity.google/docs/rules/) · [官方技能路径](https://antigravity.google/docs/skills/) · [学习提议流程](https://antigravity.google/docs/commands/learn/)
