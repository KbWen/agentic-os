#requires -Version 5.1
param(
    [string]$Target = '.',
    [string]$Source = '',
    [string]$Ref = '',
    [switch]$DryRun
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function Normalize-PathString {
    param([string]$Path)
    if ($Path -and $Path.StartsWith('\\?\')) { return $Path.Substring(4) }
    return $Path
}

function Resolve-BashLauncher {
    $candidates = @()

    # 1. Derive from `git` location — covers scoop, chocolatey, custom prefixes,
    # portable Git, GitHub Desktop. ($gitRoot)\{bin,usr\bin}\bash.exe is the
    # standard Git for Windows layout regardless of install path.
    $gitCmd = Get-Command git -ErrorAction SilentlyContinue
    if ($gitCmd) {
        $gitDir = Split-Path -Parent $gitCmd.Source   # e.g. ...\Git\cmd
        $gitRoot = Split-Path -Parent $gitDir         # e.g. ...\Git
        if ($gitRoot) {
            $candidates += @(
                (Join-Path $gitRoot 'bin\bash.exe'),
                (Join-Path $gitRoot 'usr\bin\bash.exe')
            )
        }
    }

    # 2. Static fallback (standard installer locations)
    $candidates += @(
        'C:\Program Files\Git\bin\bash.exe',
        'C:\Program Files\Git\usr\bin\bash.exe',
        'C:\Program Files (x86)\Git\bin\bash.exe'
    )

    # 3. PATH lookup for bash itself, but only after preferring real Git Bash.
    # WindowsApps\bash.exe is commonly just the WSL placeholder and breaks the
    # lightweight install flow when no distro is installed.
    $bashCmd = Get-Command bash -ErrorAction SilentlyContinue
    if ($bashCmd) { $candidates += $bashCmd.Source }

    # 4. Acceptance probe. `bash --version` proves only that a bash binary exists:
    # a bare ($gitRoot)\usr\bin\bash.exe answers it with exit 0 while carrying no
    # /usr/bin on PATH, so deploy.sh dies at `dirname` (line 4) with exit 127 and
    # writes no manifest. Probe the utilities the script actually needs, and treat
    # a process-start failure as an unusable candidate rather than aborting.
    $probe = 'command -v dirname >/dev/null 2>&1 && command -v mktemp >/dev/null 2>&1'

    foreach ($candidate in $candidates | Select-Object -Unique) {
        if (-not (Test-Path -Path $candidate -PathType Leaf)) { continue }
        if ($candidate -like '*\WindowsApps\bash.exe') { continue }
        $usable = $false
        try {
            & $candidate -c $probe *> $null
            $usable = ($LASTEXITCODE -eq 0)
        } catch {
            $usable = $false
        }
        if ($usable) { return $candidate }
    }

    return $null
}

$scriptDir = $PSScriptRoot
if (-not $scriptDir) { $scriptDir = Split-Path -Parent $PSCommandPath }
if (-not $scriptDir) { $scriptDir = (Get-Location).Path }
$scriptDir = Normalize-PathString $scriptDir
# When deployed to installers/, the project root is one level up.
$projectRoot = [System.IO.Path]::GetFullPath([System.IO.Path]::Combine($scriptDir, '..'))
# Canonical path (referenced by validate.sh contract; routing logic lives in deploy_brain.sh)
$canonical = [System.IO.Path]::GetFullPath([System.IO.Path]::Combine($projectRoot, '.agentcortex', 'bin', 'deploy.sh'))

$bashLauncher = Resolve-BashLauncher
if (-not $bashLauncher) {
    Write-Host ''
    Write-Host '[ERROR] Bash is required for deployment.' -ForegroundColor Red
    Write-Host ''
    Write-Host 'Agentic OS deploy uses a bash script under the hood.'
    Write-Host 'A bash that cannot resolve dirname/mktemp is skipped on purpose:'
    Write-Host 'the script needs a Git Bash tool environment, not just a bash binary.'
    Write-Host 'Install one of the following to get bash on Windows:'
    Write-Host ''
    Write-Host '  1. Git for Windows (recommended): https://gitforwindows.org/'
    Write-Host '     Includes Git Bash which provides bash automatically.'
    Write-Host ''
    Write-Host '  2. WSL (Windows Subsystem for Linux): wsl --install'
    Write-Host ''
    Write-Host 'After installing, rerun this script.'
    exit 1
}

# Build argument list
$bashArgs = @()
if ($DryRun) { $bashArgs += '--dry-run' }
if ($Source) { $bashArgs += '--source'; $bashArgs += $Source }
if ($Ref) { $bashArgs += '--ref'; $bashArgs += $Ref }
$bashArgs += "$Target"

# Always delegate to deploy_brain.sh — it handles install vs update routing (NVM-style).
# PS1's job is only to find bash; all dispatch logic lives in the sh wrapper.
$wrapperSh = [System.IO.Path]::Combine($scriptDir, 'deploy_brain.sh')
if (-not (Test-Path -Path $wrapperSh -PathType Leaf)) {
    Write-Error "deploy_brain.sh wrapper not found alongside this script."
    exit 1
}
& $bashLauncher $wrapperSh @bashArgs

$exitCode = if (Get-Variable LASTEXITCODE -ErrorAction SilentlyContinue) { $LASTEXITCODE } else { 0 }
exit $exitCode
