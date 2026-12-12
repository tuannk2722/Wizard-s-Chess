param(
    [Parameter(Mandatory=$true)][string]$Repo,
    [Parameter(Mandatory=$true)][ValidatePattern('^m3b-[a-zA-Z0-9_-]+$')][string]$RunName,
    [string]$Blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
)
$ErrorActionPreference = 'Stop'
$env:PYTHONUTF8 = '1'
$Repo = (Resolve-Path -LiteralPath $Repo).Path
$Output = Join-Path $Repo "validation/latest/$RunName"
if (Test-Path -LiteralPath $Output) { throw 'Choose a new run name' }
$Logs = New-Item -ItemType Directory -Path (Join-Path $Output 'logs')
$Hash = @("$PSScriptRoot/../../m3a/hash_inputs.py",$Repo,"$Repo Assets","$Repo 3d",$Output)

function Invoke-GarmentStep([string]$Step,[string]$Program,[string[]]$Arguments) {
    & $Program @Arguments *> (Join-Path $Logs.FullName "$Step.log")
    if ($LASTEXITCODE) { throw "Failure in $Step" }
}

Invoke-GarmentStep 'hash-before' python $Hash
foreach ($Step in 'source','patterns','tailor','prop','scene','check','prop_scene','review') {
    $Script = "$PSScriptRoot/$Step.py"
    if ($Step -in 'patterns','tailor','prop') {
        Invoke-GarmentStep $Step python @($Script,$Output)
    } else {
        Invoke-GarmentStep $Step $Blender @('--background','--factory-startup','--disable-autoexec',
            '--python-exit-code','1','--python',$Script,'--',$Output)
    }
}
Invoke-GarmentStep 'browser' node @("$PSScriptRoot/../browser.mjs",$Repo,$Output)
Invoke-GarmentStep 'plates' python @("$PSScriptRoot/plates.py",$Output)
Invoke-GarmentStep 'hash-after' python ($Hash + @('--after'))
Invoke-GarmentStep 'audit' python @("$PSScriptRoot/audit.py",$Output)
