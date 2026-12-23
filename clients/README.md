# 把同一份正文接入客户端

默认安装按 [INSTALL.md](../INSTALL.md) 执行。本页用于手动接入或多端共享。联接前把仓库放到长期保留的位置。个人目录放跨项目偏好，项目根 `AGENTS.md` 和项目 Skill 放团队约定。[Agent Skills 规范](https://agentskills.io/specification)

## Windows 安装一个 Skill

从 AntTrail 根打开 PowerShell，先在同一窗口执行对应客户端指南中的 `$destination` 赋值，再预览并安装。下例接入首页演练需要的知识维护 Skill。

```powershell
$anttrail = (Resolve-Path -LiteralPath '.').Path
if (-not $destination) { throw 'Set $destination using the client guide first.' }
$source = Join-Path $anttrail 'skills/project-knowledge-maintenance'
& ./clients/link-skill.ps1 -Source $source -Destination $destination -WhatIf
& ./clients/link-skill.ps1 -Source $source -Destination $destination
```

工具逐级解析源和目标路径。已有入口指向同一目录时直接复用。遇到独立同名副本或失效联接时保留现场并报错。如果创建新入口会穿过已联接的父目录，工具会停止并显示真实位置。先确认该目录归属，不要透过客户端入口向共享仓库添加技能。要装全部六项，在已确认的目标父目录逐项运行。

```powershell
Get-ChildItem -LiteralPath (Join-Path $anttrail 'skills') -Directory | ForEach-Object {
    & (Join-Path $anttrail 'clients/link-skill.ps1') -Source $_.FullName -Destination $destination
}
```

先检查客户端已有的技能列表。同一客户端若同时搜索两个个人入口，只选其中一个放置同名 Skill。需要实体文件时，在使用者选定且无冲突的位置复制完整技能目录。目录联接需要本机文件系统支持，符号链接的权限由系统决定。在其他系统上使用客户端支持的原生路径与链接方式，并在该环境验证。

## 接入全局约定

完整安装和核心安装都要保留 [AntTrail 正文](../global/AGENTS.md) 全文及署名。已有规则先备份，独立保留个人内容，冲突时请用户选择。支持内联引用的客户端可用[原生入口](antigravity.md)。Windows 上，先按客户端指南设置 `$rulePath`，在仓库根为**尚不存在**的入口准备路径。

```powershell
$anttrail = (Resolve-Path -LiteralPath '.').Path
$rulesSource = (Resolve-Path -LiteralPath (Join-Path $anttrail 'global/AGENTS.md')).Path
if (-not $rulePath) { throw 'Set $rulePath using the client guide first.' }
if (Get-Item -LiteralPath $rulePath -Force -ErrorAction SilentlyContinue) {
    throw "入口已存在，请先核对或手动合并：$rulePath"
}
[IO.Directory]::CreateDirectory((Split-Path -Parent $rulePath)) | Out-Null
```

然后选择一种方式。不要依次执行。

**同一 NTFS 卷**可用普通用户权限创建[文件硬链接](https://learn.microsoft.com/windows/win32/fileio/hard-links-and-junctions)。两个路径共享文件，就地编辑会同步。Git 切换版本或编辑器替换文件可能断开关联，更新后须复核。需要独立编辑时用副本。

```powershell
New-Item -ItemType HardLink -Path $rulePath -Target $rulesSource -ErrorAction Stop
```

**跨卷或不支持链接**时，复制正文并记下打印的上游版本。更新时手动对照合并。

```powershell
[IO.File]::Copy($rulesSource, $rulePath, $false)
git -C $anttrail rev-parse HEAD
```

如需跨卷跟随路径，可在有创建[符号链接权限](https://learn.microsoft.com/powershell/module/microsoft.powershell.management/new-item)的终端执行 `New-Item -ItemType SymbolicLink -Path $rulePath -Target $rulesSource`。常见条件是管理员权限或支持开发者模式的新版 PowerShell。Windows PowerShell 5.1 在已开启开发者模式时仍可能要求提权。无需为安装修改系统设置。

## 更新、验收和退出

1. 更新前先看 Git 差异，保留自己的修改。更新后从客户端入口回读正文，核对副本版本、硬链接关系或链接目标。
2. 在新会话从客户端原生列表找名称与描述，给一个自然任务并观察它是否读取正确正文和参考。检查显示的短链接能否打开对应文件，再检查动作和结果。读到“拟用”只表示将要读取。
3. 移除安装时先用 `Get-Item -LiteralPath <入口> -Force` 核实类型和目标，只移除自己创建的文件链接或目录联接。保留源目录、使用者已有技能和规则。手动合并过的文件只撤回本次加入的段落。
