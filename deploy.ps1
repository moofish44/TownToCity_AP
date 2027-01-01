$ErrorActionPreference = "Stop"

$source = Join-Path $PSScriptRoot "runtime\TownToCityAP\Scripts\main.lua"

$destination = "D:\SteamLibrary\steamapps\common\Town To City\TownToCity\Binaries\Win64\ue4ss\Mods\TownToCityAP\Scripts\main.lua"

Copy-Item -LiteralPath $source -Destination $destination -Force

if ((Get-FileHash $source).Hash -ne (Get-FileHash $destination).Hash) {
    throw "Deployment verification failed!"
}

Write-Host "Potato deployment successful!" -ForegroundColor Green