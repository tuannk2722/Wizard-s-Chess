param(
    [Parameter(Mandatory=$true)][string]$Repo,
    [Parameter(Mandatory=$true)][ValidatePattern('^m3b-[a-zA-Z0-9_-]+$')][string]$RunName,
    [Parameter(Mandatory=$true)][ValidateSet('hem','saddle','drape','belly','shields')][string]$Task,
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
}elseif($Task -eq 'shields'){
    $Steps='freeze','study','verify','oval','review'
    $Group='shields'
    $Audit='audit'
}else{
    $Steps='capture_horse','cut','cap','fit','boots','study','plates_horse'
    if($Task -eq 'drape'){
        $Steps='capture_horse','blanket','cap','flanks','fit','boots','study','compare_horse'
    }
    if($Task -eq 'belly'){
        $Steps='belly','fit','boots','study','belly_plate'
    }
    $Group='saddle'
    $Audit='audit'
}
foreach($Step in $Steps){
    $Script="$PSScriptRoot/$Group/$Step.py"
    if($Step -in 'hem','hem_review','cut','plates_horse','blanket','flanks','compare_horse','belly','belly_plate','review'){
        Invoke-GeometryStep $Step python @($Script,$Folder)
    }else{
        $Arguments=@('--background','--factory-startup','--disable-autoexec',
            '--python-exit-code','1','--python',$Script,'--')
        if($Task -in 'drape','belly'){ $Arguments+='--drape' }
        Invoke-GeometryStep $Step $Blender ($Arguments+@($Folder))
    }
}
Invoke-GeometryStep 'browser' node @("$PSScriptRoot/browser.mjs",$Repo,$Folder,"--$Group")
Invoke-GeometryStep 'after' python ($Hash+@('--after'))
Invoke-GeometryStep 'audit' python @("$PSScriptRoot/$Group/$Audit.py",$Folder)
