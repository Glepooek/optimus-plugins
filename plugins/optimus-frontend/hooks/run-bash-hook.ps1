# Codex 在 Windows 上执行 hook 命令时 PATH 中没有 bash，而本仓的 PreToolUse
# 门禁脚本用 bash 实现。本包装器定位 Git for Windows 的 bash.exe，把 stdin
# 与退出码原样透传，供 hooks/codex-hooks.json 的 commandWindows 使用。
# Claude Code 不读取本文件。
param(
    [Parameter(Mandatory = $true, Position = 0)][string]$ScriptPath,
    [Parameter(ValueFromRemainingArguments = $true)][string[]]$ScriptArgs
)

function Find-GitBash {
    $command = Get-Command bash.exe -ErrorAction SilentlyContinue
    if ($command) { return $command.Source }

    $candidates = @()
    $git = Get-Command git.exe -ErrorAction SilentlyContinue
    if ($git) {
        $gitRoot = Split-Path (Split-Path $git.Source -Parent) -Parent
        $candidates += (Join-Path $gitRoot 'bin\bash.exe')
        $candidates += (Join-Path $gitRoot 'usr\bin\bash.exe')
    }
    foreach ($base in @($env:ProgramFiles, ${env:ProgramFiles(x86)}, $env:LOCALAPPDATA)) {
        if (-not $base) { continue }
        $candidates += (Join-Path $base 'Programs\Git\bin\bash.exe')
        $candidates += (Join-Path $base 'Git\bin\bash.exe')
    }
    foreach ($candidate in $candidates) {
        if ($candidate -and (Test-Path -LiteralPath $candidate -PathType Leaf)) { return $candidate }
    }
    return $null
}

$bash = Find-GitBash
if (-not $bash) {
    [Console]::Error.WriteLine('未找到 Git Bash（bash.exe）；Windows 上的 shell hook 需要 Git for Windows。')
    exit 1
}
& $bash $ScriptPath @ScriptArgs
exit $LASTEXITCODE
