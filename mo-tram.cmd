@echo off
rem Mo tram Nghe To tren may Windows nay: bam dup vao tep nay. Phan chinh nam o scripts\mo_tram.py
title Nghe To - tram
if not exist "%~dp0scripts\mo_tram.py" (
  echo.
  echo   Hay giai nen ca thu muc truoc, roi bam dup lai tep nay o thu muc da giai nen.
  echo.
  pause
  exit /b 1
)
cd /d "%~dp0"
chcp 65001 >nul
set "PYTHONUTF8=1"
if exist ".venv-tram\Scripts\python.exe" goto chay
set "PY="
for %%V in (3.13 3.14 3.15 3.12 3.11) do if not defined PY py -%%V -c "" >nul 2>nul && set "PY=py -%%V"
if not defined PY python -c "import sys; sys.exit(not (3, 11) <= sys.version_info[:2] <= (3, 15))" >nul 2>nul && set "PY=python"
if not defined PY goto thieu
echo.
echo   Lan dau: dung cho rieng cho tram, chung mot phut. May can co mang.
%PY% -m venv .venv-tram
if errorlevel 1 goto loi
:chay
".venv-tram\Scripts\python.exe" scripts\mo_tram.py %*
if errorlevel 1 goto loi
exit /b 0
:thieu
echo.
echo   May nay chua co Python hop voi tram, tu 3.11 den 3.15.
echo   Mo Microsoft Store, tim "Python 3.13", bam cai dat, roi bam dup lai tep nay.
echo.
if /i not "%~1"=="--khong-hoi" pause
exit /b 1
:loi
echo.
echo   Tram chua chay duoc. Doc dong chu o tren, sua roi bam dup lai tep nay.
echo.
if /i not "%~1"=="--khong-hoi" pause
exit /b 1
