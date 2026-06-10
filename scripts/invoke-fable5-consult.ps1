param(
    [Parameter(Mandatory = $true)]
    [string]$PromptFile,

    [string]$OutFile,

    [string]$Model = "claude-fable-5",

    [ValidateSet("low", "medium", "high", "xhigh", "max")]
    [string]$Effort = "max",

    [decimal]$MaxBudgetUsd = 0.75,

    [ValidateSet("json", "text")]
    [string]$OutputFormat = "json",

    [string[]]$AddDir = @(),

    [string[]]$AllowedTools = @(),

    [switch]$KeepToolsEnabled,

    [switch]$NoExecute
)

$ErrorActionPreference = "Stop"
$scriptPath = Join-Path $PSScriptRoot "invoke_fable5_consult.py"
$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) {
    $python = Get-Command python3 -ErrorAction SilentlyContinue
}
if (-not $python) {
    throw "Python was not found on PATH."
}

$budgetText = $MaxBudgetUsd.ToString([System.Globalization.CultureInfo]::InvariantCulture)
$argsList = @(
    $scriptPath,
    "--prompt-file", $PromptFile,
    "--model", $Model,
    "--effort", $Effort,
    "--max-budget-usd", $budgetText,
    "--output-format", $OutputFormat
)

if ($OutFile) {
    $argsList += @("--out-file", $OutFile)
}
foreach ($dir in $AddDir) {
    $argsList += @("--add-dir", $dir)
}
foreach ($tool in $AllowedTools) {
    $argsList += @("--allowed-tools", $tool)
}
if ($KeepToolsEnabled) {
    $argsList += "--keep-tools-enabled"
}
if ($NoExecute) {
    $argsList += "--no-execute"
}

& $python.Source @argsList
exit $LASTEXITCODE
