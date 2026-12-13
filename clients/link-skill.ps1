# SPDX-License-Identifier: MIT
# Copyright (c) 2026 zhaotingding
# Link one complete local skill into a Windows client skill directory.
[CmdletBinding(SupportsShouldProcess = $true)]
param(
    [Parameter(Mandatory = $true)][string] $Source,
    [Parameter(Mandatory = $true)][string] $Destination
)

$ErrorActionPreference = 'Stop'
if ([Environment]::OSVersion.Platform -ne [PlatformID]::Win32NT) {
    throw 'This helper creates directory junctions on Windows.'
}

# Resolve each existing component. A redirected ancestor can change where a new entry lands.
function Resolve-SkillPath([string]$Path, [int]$Depth = 0) {
    if ($Depth -gt 32) { throw "Link chain too deep: $Path" }
    $full = [IO.Path]::GetFullPath($Path)
    $current = [IO.Path]::GetPathRoot($full)
    foreach ($part in $full.Substring($current.Length).Split('\', [StringSplitOptions]::RemoveEmptyEntries)) {
        $current = [IO.Path]::Combine($current, $part)
        try { $item = Get-Item -LiteralPath $current -Force -ErrorAction Stop }
        catch [System.Management.Automation.ItemNotFoundException] { continue }
        if ($item.LinkType -notin 'Junction','SymbolicLink') { continue }

        $target = @($item.Target)[0]
        if (-not $target) { throw "Broken link or unreadable target: $current" }
        $next = [IO.Path]::Combine([IO.Path]::GetDirectoryName($current), $target)
        $resolved = Resolve-SkillPath $next ($Depth + 1)
        if (-not [IO.Directory]::Exists($resolved)) { throw "Broken directory link: $current -> $resolved" }
        $current = $resolved
    }
    return $current
}

$sourceDir = Get-Item -LiteralPath $Source -Force
if (-not $sourceDir.PSIsContainer -or -not (Test-Path -LiteralPath (Join-Path $sourceDir.FullName 'SKILL.md') -PathType Leaf)) {
    throw 'Select a single skill directory containing SKILL.md.'
}
$parentPath = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Destination)
$linkPath = [IO.Path]::Combine($parentPath, $sourceDir.Name)
$origin = Resolve-SkillPath $sourceDir.FullName
$resolvedLink = Resolve-SkillPath $linkPath

# Reuse the same directory, but never add a new skill through a shared parent.
if ($resolvedLink -eq $origin) { "Already linked: $linkPath"; return }
if (Test-Path -LiteralPath $linkPath) {
    throw "Entry already exists and was preserved: $linkPath"
}
if ($resolvedLink -ne $linkPath) {
    throw "Redirected parent: $linkPath -> $resolvedLink. Manage the real destination explicitly."
}
if ($resolvedLink.StartsWith($origin + '\', [StringComparison]::OrdinalIgnoreCase)) {
    throw 'The destination would make the source directory contain its own link.'
}
if ($PSCmdlet.ShouldProcess($linkPath, "Create a directory junction to $origin")) {
    [IO.Directory]::CreateDirectory($parentPath) | Out-Null
    New-Item -ItemType Junction -Path $linkPath -Target $origin | Select-Object FullName, LinkType, Target
}
