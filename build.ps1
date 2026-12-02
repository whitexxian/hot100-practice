$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

python -m PyInstaller --noconfirm --clean --windowed --onedir `
    --name Hot100Practice `
    --distpath (Join-Path $PSScriptRoot 'dist') `
    --workpath (Join-Path $PSScriptRoot 'build') `
    --specpath $PSScriptRoot `
    --add-data 'official_content.json;.' `
    --add-data 'official_assets;official_assets' `
    (Join-Path $PSScriptRoot 'main.py')

if ($LASTEXITCODE -ne 0) { throw 'PyInstaller failed.' }
Write-Host "Release: $PSScriptRoot\dist\Hot100Practice\Hot100Practice.exe"
