@echo off
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0sign_release.ps1" %*
