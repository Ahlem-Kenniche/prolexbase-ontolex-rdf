param(
  [Parameter(Mandatory=$true)][string]$Jar,
  [Parameter(Mandatory=$true)][string]$Ontology,
  [int]$HeapGB = 6,
  [ValidateSet('consistency','unsatisfiable')][string]$Action = 'consistency',
  [string]$Log = 'hermit_result.log'
)
$ErrorActionPreference = 'Stop'
$jarPath = (Resolve-Path -LiteralPath $Jar).Path
$ontologyPath = (Resolve-Path -LiteralPath $Ontology).Path
$uri = [System.Uri]::new($ontologyPath).AbsoluteUri
$flag = if ($Action -eq 'consistency') { '-k' } else { '-U' }
$java = (Get-Command java.exe -ErrorAction Stop).Source
"HermiT | $(Get-Date -Format o) | $Action | ontology=$uri | maxHeap=${HeapGB}G" | Set-Content -Path $Log -Encoding UTF8
$sw = [System.Diagnostics.Stopwatch]::StartNew()
& $java "-Xmx${HeapGB}g" -jar $jarPath $flag -v2 $uri 2>&1 | Tee-Object -FilePath $Log -Append
$exitCode = $LASTEXITCODE
$sw.Stop()
"Elapsed_wall_seconds=$([math]::Round($sw.Elapsed.TotalSeconds,3)); process_exit_code=$exitCode" | Tee-Object -FilePath $Log -Append
if ($exitCode -ne 0) { throw "HermiT failed: $exitCode" }
