# ViceCityGoPros setup for Windows. Gets Python from its own package on nuget.org for this run only, checks it, and runs setup.py.
# Nothing gets installed, and Python is deleted again at the end.
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$url = 'https://api.nuget.org/v3-flatcontainer/python/3.12.8/python.3.12.8.nupkg'
$sum = '406856BE971D957E0BEE7A5CEFE20A5EC78D70A495E9E33CD0E53D31FAEC049D'
$tmp = Join-Path ([IO.Path]::GetTempPath()) ('ViceCityGoPros-' + [Guid]::NewGuid().ToString('N'))
$code = 1
try {
    New-Item -ItemType Directory -Path $tmp | Out-Null
    $zip = Join-Path $tmp 'python.zip'
    Write-Host 'Getting Python for this run (14 MB)...'
    [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
    Invoke-WebRequest -Uri $url -OutFile $zip -UseBasicParsing
    if ((Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash -ne $sum) { throw 'The download was damaged. Run this again.' }
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    [IO.Compression.ZipFile]::ExtractToDirectory($zip, (Join-Path $tmp 'python'))
    & (Join-Path $tmp 'python\tools\python.exe') -I (Join-Path $PSScriptRoot 'setup.py') @args
    $code = $LASTEXITCODE
} catch {
    Write-Host ''
    Write-Host "IT DID NOT WORK. $($_.Exception.Message)"
    Write-Host "The mod still works on your helmet, with the game's own small camera. The car mounts need this setup."
} finally {
    if (Test-Path -LiteralPath $tmp) { Remove-Item -LiteralPath $tmp -Recurse -Force -ErrorAction SilentlyContinue }
}
exit $code
