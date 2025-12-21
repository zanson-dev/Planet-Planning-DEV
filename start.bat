
@echo off
setlocal EnableDelayedExpansion

if "%PPP_LLM_FORMAT%"=="" (
  set PPP_LLM_FORMAT=openai
  echo "PPP_LLM_FORMAT not set, defaulting to 'openai'"
)
if "%PPP_LLM_ENDPOINT%"=="" (
  set PPP_LLM_ENDPOINT=http://127.0.0.1:1234/v1/chat/completions
  echo "PPP_LLM_ENDPOINT not set, defaulting to 'http://127.0.0.1:1234/v1/chat/completions'"
)
if "%PPP_LLM_MODEL%"=="" (
  set PPP_LLM_MODEL=openai/gpt-oss-20b
  echo "PPP_LLM_MODEL not set, defaulting to 'openai/gpt-oss-20b'"
)
if "%PPP_LLM_RETRIES%"=="" set PPP_LLM_RETRIES=3
if "%PPP_LLM_RETRY_DELAY%"=="" set PPP_LLM_RETRY_DELAY=2
if "%PPP_LLM_ENDPOINT_FALLBACK%"=="" set PPP_LLM_ENDPOINT_FALLBACK=
if "%PPP_LLM_HEALTH_ENDPOINT%"=="" set PPP_LLM_HEALTH_ENDPOINT=

echo Starting LLM..
set /a PPP_LLM_TOTAL=3
set /a PPP_LLM_MISSING=0
if "%PPP_LLM_FORMAT%"=="" set /a PPP_LLM_MISSING+=1
if "%PPP_LLM_ENDPOINT%"=="" set /a PPP_LLM_MISSING+=1
if "%PPP_LLM_MODEL%"=="" set /a PPP_LLM_MISSING+=1
set /a PPP_LLM_OK=%PPP_LLM_TOTAL%-%PPP_LLM_MISSING%

if !PPP_LLM_MISSING! GTR 0 (
  echo Something went wrong, only !PPP_LLM_OK! of !PPP_LLM_TOTAL! were able to start
  echo Trying again...
  echo Failed....
) else (
  set /a PPP_LLM_TRY=0
  set PPP_LLM_READY=0
  set PPP_LLM_USED_FALLBACK=0
  :ppp_llm_retry
  set /a PPP_LLM_TRY+=1
  call :ppp_check_endpoint "%PPP_LLM_ENDPOINT%"
  if "!PPP_LLM_READY!"=="1" (
    echo All !PPP_LLM_TOTAL! LLM settings are configured.
    goto ppp_llm_done
  )
  if "!PPP_LLM_USED_FALLBACK!"=="0" if not "%PPP_LLM_ENDPOINT_FALLBACK%"=="" (
    set PPP_LLM_USED_FALLBACK=1
    set PPP_LLM_ENDPOINT=%PPP_LLM_ENDPOINT_FALLBACK%
    echo Falling back to "%PPP_LLM_ENDPOINT%"
  )
  if !PPP_LLM_TRY! LSS %PPP_LLM_RETRIES% (
    echo Something went wrong, LLM endpoint not reachable (attempt !PPP_LLM_TRY! of %PPP_LLM_RETRIES%).
    echo Trying again...
    timeout /t %PPP_LLM_RETRY_DELAY% /nobreak > nul
    goto ppp_llm_retry
  )
  echo Failed....
)
:ppp_llm_done
echo ----success-----
if not "%PPP_LLM_FORMAT%"=="" echo PPP_LLM_FORMAT
if not "%PPP_LLM_ENDPOINT%"=="" echo PPP_LLM_ENDPOINT
if not "%PPP_LLM_MODEL%"=="" echo PPP_LLM_MODEL
echo ----failed-----
if "%PPP_LLM_FORMAT%"=="" echo PPP_LLM_FORMAT
if "%PPP_LLM_ENDPOINT%"=="" echo PPP_LLM_ENDPOINT
if "%PPP_LLM_MODEL%"=="" echo PPP_LLM_MODEL
echo ----------------
echo Current values;
echo PPP_LLM_FORMAT = "%PPP_LLM_FORMAT%"
echo PPP_LLM_ENDPOINT = "%PPP_LLM_ENDPOINT%"
echo PPP_LLM_MODEL = "%PPP_LLM_MODEL%"

echo Starting server...
cd /d "%~dp0"
python -m pip install -r requirements.txt > nul 2>&1
echo Checking for updates...
"pythonScript" = "from app import create_app app, socketio = create_app() if __name__ == """__main__""": socketio.run(app, host="""0.0.0.0""", port=5000, debug=True)

python run.py
if defined CI goto :eof
echo Server stopped. Press any key to exit...
pause

exit /b

:ppp_check_endpoint
set PPP_LLM_READY=0
powershell -NoProfile -Command "param($endpoint,$format,$health); if (-not $health) { $u=[uri]::new($endpoint); $base = '{0}://{1}:{2}' -f $u.Scheme,$u.Host,$u.Port; if ($format -eq 'openai') { $health = $base + '/v1/models' } elseif ($format -eq 'ollama') { $health = $base + '/api/tags' } else { $health = $endpoint } } Write-Output ('Checking LLM health at \"{0}\"' -f $health); try { $resp = Invoke-WebRequest -Uri $health -Method Get -TimeoutSec 3 -UseBasicParsing; if ($resp.StatusCode -ge 200 -and $resp.StatusCode -lt 500) { exit 0 } else { exit 1 } } catch { exit 1 }" -ArgumentList "%~1","%PPP_LLM_FORMAT%","%PPP_LLM_HEALTH_ENDPOINT%"
if !errorlevel! == 0 set PPP_LLM_READY=1
exit /b
