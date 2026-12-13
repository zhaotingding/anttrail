# Google Antigravity

**原生发现已有本机审查记录，公开版冷启动盲测待补。** 2026-12-12 的 Antigravity 2.37.0 独立审查记录使用了下述规则引用与技能清单。首次验证时记录当前 App、IDE 或 CLI、版本、操作系统与模型。

## 安装位置

| 作用域 | 一种官方规则入口 | Skill 目录 |
| --- | --- | --- |
| 个人 | `~/.gemini/AGENTS.md` | `~/.gemini/config/skills/<name>/` |
| 工作区 | 项目根 `AGENTS.md` | `.agents/skills/<name>/` |

**直接打开业务项目根。** [默认发现](https://antigravity.google/docs/customization-discovery/)从工作区目录向上查到仓库根，不向下搜索各子项目。打开混合父目录时，即使能读到子项目代码，也不能据此假定它的规则已加载。显式清单可额外指定位置。

## 推荐使用原生引用和清单

先确认已有的 `GEMINI.md` 或 `AGENTS.md`。只选一个有效入口，保留个人补充。以下假设 AntTrail 存放在 `D:/Tools/anttrail`，请替换为实际路径。

在 `~/.gemini/AGENTS.md` 加入一行[内联引用](https://antigravity.google/docs/rules/)，无需建立系统链接。

```text
@[AntTrail 全局约定](D:/Tools/anttrail/global/AGENTS.md)
```

在 `~/.gemini/config/skills.json` 的 `entries` 中合并要用的目录。清单里的 `path` 使用绝对路径，勿写 `~`。`include_only` 限制本条入口，不会关闭其他入口或标准目录。以下仅接入知识维护技能。

```json
{
  "entries": [
    {
      "path": "D:/Tools/anttrail/skills",
      "include_only": ["project-knowledge-maintenance"]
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

1. 打开用时小报工作副本，确认全局与项目规则可读，示例 Skill 出现在原生列表中。
2. 在新会话给出首页的自然问题，查看实际选择、读取和链接。点击 Skill 名称，再打开字段参考，核对目标确属同一份项目知识。
3. 对已批准的项目经验运行写回演练，然后用另一客户端检查它。若使用原生 `/learn`，核对提议的文本、目的地与作用域后再批准。跨项目规则的更新仍需具体授权。
4. 只将实际走通的层级记入兼容记录，如实留下入口、版本、链接显示或选用方面的差异。

[官方规则路径](https://antigravity.google/docs/rules/) · [官方技能路径](https://antigravity.google/docs/skills/) · [学习提议流程](https://antigravity.google/docs/commands/learn/)
