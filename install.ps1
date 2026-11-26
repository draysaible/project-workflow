<#
Installs the project-workflow skills for Claude Code and Codex in one go.

  .\install.ps1            install (skips skills that are already there)
  .\install.ps1 -Update    replace installed copies with this version
  .\install.ps1 -Only claude|codex   install for one agent only

Skills are copied to:
  Claude Code  ~\.claude\skills\
  Codex        ~\.agents\skills\
#>
param(
    [switch]$Update,
    [ValidateSet("all", "claude", "codex")][string]$Only = "all",
    [string]$Root = $HOME
)
$ErrorActionPreference = "Stop"
$source = Join-Path $PSScriptRoot "skills"
$skills = @("new-project", "project-files")
$targets = [ordered]@{}
if ($Only -in "all", "claude") { $targets["Claude Code"] = Join-Path $Root ".claude\skills" }
if ($Only -in "all", "codex") { $targets["Codex"] = Join-Path $Root ".agents\skills" }

foreach ($agent in $targets.Keys) {
    $dir = $targets[$agent]
    New-Item -ItemType Directory -Force -Path $dir | Out-Null
    foreach ($skill in $skills) {
        $dest = Join-Path $dir $skill
        if (Test-Path $dest) {
            if (-not $Update) {
                Write-Host "skipped   $agent  $skill (already installed; run with -Update to replace)"
                continue
            }
            Remove-Item -Recurse -Force $dest
            $verb = "updated "
        } else {
            $verb = "installed"
        }
        Copy-Item -Recurse (Join-Path $source $skill) $dest
        Get-ChildItem $dest -Recurse -Directory -Filter "__pycache__" | Remove-Item -Recurse -Force
        Write-Host "$verb $agent  $skill -> $dest"
    }
}

$py = Get-Command py -ErrorAction SilentlyContinue
if (-not $py) { $py = Get-Command python -ErrorAction SilentlyContinue }
if (-not $py) { Write-Host "Note: Python 3 was not found. The skills' scripts need it: https://www.python.org/downloads/" }
Write-Host "Done. Start a new Claude Code or Codex session to use the skills."
