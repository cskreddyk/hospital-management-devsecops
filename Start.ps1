$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (!(Test-Path .env)) {
  py -3 scripts/init.py
  if ($LASTEXITCODE) { throw 'Install Python 3 with the Windows launcher.' }
}
docker build -t hms:local .
if ($LASTEXITCODE) { throw 'Docker build failed' }
docker compose up -d
if ($LASTEXITCODE) { throw 'Check docker compose logs' }
docker compose ps -a
