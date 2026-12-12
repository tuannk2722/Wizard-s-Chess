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

function Invoke-MantleStep([string]$Step,[string]$Program,[string[]]$Arguments) {
    & $Program @Arguments *> (Join-Path $Logs.FullName "$Step.log")
    if ($LASTEXITCODE) { throw "Failure in $Step" }
}

Invoke-MantleStep 'before' python $Hash
Invoke-MantleStep 'inputs' python @("$PSScriptRoot/check_fit.py",$Output,'--inputs')
foreach ($Step in 'reference','capture','pattern','seat','fairing','dress','validate','contact','clearances') {
    $Script = "$PSScriptRoot/$Step.py"
    if ($Step -in 'pattern') {
        Invoke-MantleStep $Step python @($Script,$Output)
    } else {
        Invoke-MantleStep $Step $Blender @('--background','--factory-startup','--disable-autoexec',
            '--python-exit-code','1','--python',$Script,'--',"$Repo/validation/latest/m3a",$Output)
    }
    if ($Step -eq 'seat') {
        Invoke-MantleStep 'drape' python @($Script,'--shape',$Output)
        Invoke-MantleStep 'rear' $Blender @('--background','--factory-startup','--disable-autoexec',
            '--python-exit-code','1','--python',$Script,'--','--rear',$Output)
        Invoke-MantleStep 'back' python @($Script,'--shape','--back',$Output)
        Invoke-MantleStep 'pads' $Blender @('--background','--factory-startup','--disable-autoexec',
            '--python-exit-code','1','--python',"$PSScriptRoot/pads.py",'--',$Output)
        Invoke-MantleStep 'margin' python @($Script,'--shape','--back','--pads',$Output)
    }
}
Invoke-MantleStep 'chrome' node @("$PSScriptRoot/../browser.mjs",$Repo,$Output,'--mantles')
Invoke-MantleStep 'plates' python @("$PSScriptRoot/plates.py",$Output)
Invoke-MantleStep 'after' python ($Hash + @('--after'))
Invoke-MantleStep 'audit' python @("$PSScriptRoot/check_fit.py",$Output)
