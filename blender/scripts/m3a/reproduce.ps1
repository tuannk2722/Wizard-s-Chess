param(
    [Parameter(Mandatory = $true)][string]$RepoRoot,
    [Parameter(Mandatory = $true)][string]$AssetRoot,
    [Parameter(Mandatory = $true)][string]$ScanRoot,
    [Parameter(Mandatory = $true)][string]$OutputRoot,
    [string]$Blender53 = (Get-Command blender.exe).Source,
    [string]$BlenderLts
)

$ErrorActionPreference = 'Stop'
if (-not $BlenderLts) {
    $BlenderLts = Join-Path $RepoRoot '.local-tools/blender-4.5.9-windows-x64/blender.exe'
}
$RepoRoot = (Resolve-Path -LiteralPath $RepoRoot).Path
$AssetRoot = (Resolve-Path -LiteralPath $AssetRoot).Path
$ScanRoot = (Resolve-Path -LiteralPath $ScanRoot).Path
$out = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputRoot)
$scratch = Join-Path $RepoRoot 'validation\latest'
if ((Test-Path -LiteralPath $out) -or -not $out.StartsWith($scratch + '\', [StringComparison]::OrdinalIgnoreCase)) {
    throw 'Use a new output folder under the project validation/latest directory.'
}
$logRoot = New-Item -ItemType Directory -Path (Join-Path $out 'logs')
$cli = @('--background', '--factory-startup', '--disable-autoexec', '--threads', '4', '--python-exit-code', '1')

function Run-Blender($binary, $stage, $script, $scriptArgs) {
    $log = Join-Path $logRoot "$stage.log"
    $scriptPath = Join-Path $PSScriptRoot $script
    $previousEap = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    & $binary @cli --python $scriptPath -- @scriptArgs *> $log
    $status = $LASTEXITCODE
    $ErrorActionPreference = $previousEap
    if ($status -ne 0) { throw "$stage stopped with exit code $status. See $log" }
}

function Run-Python($stage, $script, $scriptArgs) {
    $log = Join-Path $logRoot "$stage.log"
    & python (Join-Path $PSScriptRoot $script) @scriptArgs *> $log
    if ($LASTEXITCODE -ne 0) { throw "$stage stopped with exit code $LASTEXITCODE. See $log" }
}

$snapshotArgs = @($RepoRoot, $AssetRoot, $ScanRoot, $out)
$inputArgs = @($AssetRoot, $ScanRoot, $out)
Run-Python 'hashes-before' 'hash_inputs.py' $snapshotArgs
Run-Blender $Blender53 'toolchain-5-3' 'survey.py' ($inputArgs + @('--toolchain'))
Run-Blender $BlenderLts 'toolchain-4-5' 'survey.py' ($inputArgs + @('--toolchain'))
Run-Blender $Blender53 'survey' 'survey.py' $inputArgs
Run-Blender $Blender53 'previews' 'previews.py' $inputArgs
Run-Blender $Blender53 'measure' 'measure.py' @($AssetRoot, $out)
Run-Blender $Blender53 'landmarks' 'landmarks.py' $inputArgs
Run-Python 'evaluate' 'evaluate.py' @($out)
Run-Blender $Blender53 'reference-patches' 'landmarks.py' ($inputArgs + @('--scales', (Join-Path $out 'scale-manifest.json')))
Run-Python 'plates' 'plates.py' @($out)
Run-Python 'report-tables' 'report_tables.py' @($out)
Run-Blender $Blender53 'verify-baselines' 'verify.py' @($RepoRoot, $AssetRoot, $out)
Run-Blender $Blender53 'read-legacy-project-scenes' 'verify.py' @($RepoRoot, $AssetRoot, $out, '--legacy')
$ltsOut = Join-Path $out 'toolchain/lts-measurement-check'
New-Item -ItemType Directory -Path $ltsOut | Out-Null
Run-Blender $BlenderLts 'lts-measurement-check' 'measure.py' @($AssetRoot, $ltsOut, '--asset', 'pawn_body', '--asset', 'king_scabbard')
Run-Python 'hashes-after' 'hash_inputs.py' ($snapshotArgs + @('--after'))
Write-Output "Computed artifacts are in $out. Copy the reviewed Markdown reports before running qa.py."
