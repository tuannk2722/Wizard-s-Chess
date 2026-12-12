param(
    [Parameter(Mandatory=$true)][string]$Repo,
    [Parameter(Mandatory=$true)][ValidatePattern('^m3b-[a-zA-Z0-9_-]+$')][string]$RunName,
    [string]$Blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
)
$env:PYTHONUTF8 = '1'
$Repo = (Resolve-Path -LiteralPath $Repo -ErrorAction Stop).Path
$Output = Join-Path $Repo "validation/latest/$RunName"
if (Test-Path -LiteralPath $Output) { throw 'Choose a new run name' }
$Logs = New-Item -ItemType Directory -Path (Join-Path $Output 'logs') -ErrorAction Stop
$Hash = @("$PSScriptRoot/../../m3a/hash_inputs.py",$Repo,"$Repo Assets","$Repo 3d",$Output)

function Invoke-ArmStep([string]$Step,[string]$Program,[string[]]$Arguments) {
    & $Program @Arguments *> (Join-Path $Logs.FullName "$Step.log")
    if ($LASTEXITCODE) { throw "Failure in $Step" }
}

Invoke-ArmStep 'before' python $Hash
foreach ($Step in 'sections','make','folds','arms_scene','verify','digits','elbow') {
    $Script = "$PSScriptRoot/$Step.py"
    if ($Step -in 'sections','make','digits') {
        Invoke-ArmStep $Step python @($Script,$Output)
    } else {
        Invoke-ArmStep $Step $Blender @('--background','--factory-startup','--disable-autoexec',
            '--python-exit-code','1','--python',$Script,'--',"$Repo/validation/latest/m3a",$Output)
    }
}
Invoke-ArmStep 'chrome' node @("$PSScriptRoot/../browser.mjs",$Repo,$Output,'--arms')
Invoke-ArmStep 'plates' python @("$PSScriptRoot/review_arms.py",$Output)
Invoke-ArmStep 'after' python ($Hash + @('--after'))
Invoke-ArmStep 'audit' python @("$PSScriptRoot/review_arms.py",$Output,'--verify')
