param(
    [Parameter(Mandatory=$true)][string]$Repo,
    [Parameter(Mandatory=$true)][string]$Output,
    [string]$Blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
)
$ErrorActionPreference = 'Stop'
$env:PYTHONUTF8 = '1'
$Repo = (Resolve-Path -LiteralPath $Repo).Path
$Baseline = Join-Path $Repo 'validation/latest/m3a'
$HashScript = Join-Path $PSScriptRoot '../m3a/hash_inputs.py'
if (Test-Path -LiteralPath $Output) { throw 'Choose a new scratch folder' }
$Logs = New-Item -ItemType Directory -Path (Join-Path $Output 'logs')
$Output = (Resolve-Path -LiteralPath $Output).Path

function Invoke-LocalStudy([string]$Label, [string]$Program, [string[]]$Arguments) {
    & $Program @Arguments *> (Join-Path $Logs.FullName "$Label.log")
    if ($LASTEXITCODE -ne 0) { throw "Failed $Label" }
}

$Inputs = @($HashScript, $Repo, "$Repo Assets", "$Repo 3d", $Output)
Invoke-LocalStudy 'hash-before' python $Inputs
foreach ($Stage in 'prepare','rest_check','samples','gauge','inspect_samples','render') {
    Invoke-LocalStudy $Stage $Blender @('--background','--factory-startup','--disable-autoexec',
        '--python-exit-code','1','--python',"$PSScriptRoot/$Stage.py",'--',$Baseline,$Output)
}
Invoke-LocalStudy 'browser' node @("$PSScriptRoot/browser.mjs",$Repo,$Output)
Invoke-LocalStudy 'plates' python @("$PSScriptRoot/plates.py",$Output)
Invoke-LocalStudy 'hash-after' python ($Inputs + @('--after'))
Invoke-LocalStudy 'qa' python @("$PSScriptRoot/qa.py",$Baseline,$Output)
