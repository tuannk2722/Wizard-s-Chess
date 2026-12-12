param(
    [Parameter(Mandatory=$true)][string]$Repo,
    [Parameter(Mandatory=$true)][ValidatePattern('^m3b-[a-zA-Z0-9_-]+$')][string]$RunName,
    [Parameter(Mandatory=$true)][ValidateSet('hem','saddle')][string]$Task,
    [string]$Blender='C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
)
$env:PYTHONUTF8='1'
$Repo=(Resolve-Path -LiteralPath $Repo -ErrorAction Stop).Path
$Folder=Join-Path $Repo "validation/latest/$RunName"
if(Test-Path -LiteralPath $Folder){throw 'Choose a new run name'}
$Logs=New-Item -ItemType Directory -Path "$Folder/logs" -ErrorAction Stop
$Hash=@("$PSScriptRoot/../m3a/hash_inputs.py",$Repo,"$Repo Assets","$Repo 3d",$Folder)
function Invoke-GeometryStep([string]$Name,[string]$Exe,[string[]]$Params){
    & $Exe @Params *> (Join-Path $Logs.FullName "$Name.log")
    if($LASTEXITCODE){throw "Failed at $Name"}
}
Invoke-GeometryStep 'before' python $Hash
if($Task -eq 'hem'){
    $Steps='hem','fairing','dress','validate','contact','clearances','hem_review'
    $Group='mantles'
    $Audit='check_fit'
}else{
    $Steps='capture_horse','cut','cap','fit','boots','study','plates_horse'
    $Group='saddle'
    $Audit='audit'
}
foreach($Step in $Steps){
    $Script="$PSScriptRoot/$Group/$Step.py"
    if($Step -in 'hem','hem_review','cut','plates_horse'){
        Invoke-GeometryStep $Step python @($Script,$Folder)
    }else{
        Invoke-GeometryStep $Step $Blender @('--background','--factory-startup','--disable-autoexec',
            '--python-exit-code','1','--python',$Script,'--',$Folder)
    }
}
Invoke-GeometryStep 'browser' node @("$PSScriptRoot/browser.mjs",$Repo,$Folder,"--$Group")
Invoke-GeometryStep 'after' python ($Hash+@('--after'))
Invoke-GeometryStep 'audit' python @("$PSScriptRoot/$Group/$Audit.py",$Folder)
