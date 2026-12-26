@echo off
rem Mo trang Nghe To tren may Windows nay, khong phai cai gi: bam dup vao tep nay. Phan chinh nam o web\mo_trang.ps1
title Nghe To
if not exist "%~dp0web\mo_trang.ps1" (
  echo.
  echo   Hay giai nen ca thu muc truoc, roi bam dup lai tep nay o thu muc da giai nen.
  echo.
  pause
  exit /b 1
)
chcp 65001 >nul
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0web\mo_trang.ps1" %*
if errorlevel 1 pause
