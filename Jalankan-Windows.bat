@echo off
setlocal
chcp 65001 >nul
title Pendamping Konversi Media
cd /d "%~dp0"
echo.
echo  ===== Pendamping Konversi Media =====
echo.

set "VPY=%~dp0.venv\Scripts\python.exe"
if exist "%VPY%" goto update

echo  Persiapan pertama kali. Ini butuh internet dan beberapa menit.
echo.
set "PY="
where py >nul 2>nul && (py -3 -c "import sys" >nul 2>nul && set "PY=py -3")
if not defined PY (python -c "import sys" >nul 2>nul && set "PY=python")
if not defined PY if exist "%LocalAppData%\Programs\Python\Python313\python.exe" set "PY="%LocalAppData%\Programs\Python\Python313\python.exe""
if not defined PY if exist "%LocalAppData%\Programs\Python\Python312\python.exe" set "PY="%LocalAppData%\Programs\Python\Python312\python.exe""
if defined PY goto mkvenv

echo  Python belum ada di komputer ini. Mencoba memasang Python 3.12 otomatis...
where winget >nul 2>nul || goto nopython
winget install -e --id Python.Python.3.12 --scope user --silent --accept-package-agreements --accept-source-agreements
if exist "%LocalAppData%\Programs\Python\Python312\python.exe" (
  set "PY="%LocalAppData%\Programs\Python\Python312\python.exe""
  goto mkvenv
)
:nopython
echo.
echo  Python tidak bisa dipasang otomatis.
echo  Silakan pasang dari https://www.python.org/downloads/
echo  (centang "Add python.exe to PATH" saat memasang), lalu klik dua kali file ini lagi.
start "" https://www.python.org/downloads/
pause
exit /b 1

:mkvenv
echo  Membuat lingkungan Python...
%PY% -m venv "%~dp0.venv"
if not exist "%VPY%" (
  echo  Gagal membuat lingkungan Python.
  pause
  exit /b 1
)
echo  Memasang komponen: yt-dlp, ffmpeg, deno ...
"%VPY%" -m pip install --disable-pip-version-check -q --upgrade pip
"%VPY%" -m pip install --disable-pip-version-check -q "yt-dlp[default]" imageio-ffmpeg deno
if errorlevel 1 (
  echo  Gagal memasang komponen. Periksa koneksi internet lalu coba lagi.
  rmdir /s /q "%~dp0.venv"
  pause
  exit /b 1
)
goto run

:update
echo  Memeriksa pembaruan yt-dlp (agar tetap bisa mengunduh dari YouTube dan lainnya)...
"%VPY%" -m pip install --disable-pip-version-check -q --upgrade "yt-dlp[default]" >nul 2>nul

:run
echo.
"%VPY%" "%~dp0pendamping.py"
if errorlevel 1 pause
endlocal
