$bat = Join-Path $PSScriptRoot "start.bat"
& $bat @args
exit $LASTEXITCODE
