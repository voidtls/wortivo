@echo off
chcp 65001 >nul
setlocal
rem DEUTSCH FAST TRACK - zapusk lokalnogo servera (bez prav administratora, nichego ne skachivaet).
rem Logika (svobodnyj port 8080-8099, bind 127.0.0.1, ozhidanie gotovnosti, otkrytie brauzera) - v start_server.py.
cd /d "%~dp0"
title DEUTSCH FAST TRACK

set "PYCMD="
py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 7) else 1)" >nul 2>&1
if not errorlevel 1 set "PYCMD=py -3"
if defined PYCMD goto run

rem Zaglushka Microsoft Store (python.exe v WindowsApps) na lyuboj zapusk s argumentami vozvrashchaet kod 9009
rem i nichego ne vypolnyaet - takaya proverka ee ne primet za Python.
python -c "import sys; sys.exit(0 if sys.version_info >= (3, 7) else 1)" >nul 2>&1
if not errorlevel 1 set "PYCMD=python"
if defined PYCMD goto run
goto nopython

:run
if not exist "%~dp0start_server.py" goto nohelper
%PYCMD% "%~dp0start_server.py" --dir "%~dp0dist" %*
if errorlevel 1 goto failed
goto end

:nohelper
echo.
echo Не найден файл start_server.py рядом с START_WINDOWS.bat.
echo Распакуйте архив целиком в обычную папку (не запускайте из окна ZIP) и запустите снова.
goto failed

:nopython
echo.
echo Python 3 не найден. Он нужен, чтобы открыть сайт с вашего компьютера (без интернета).
echo Сам скрипт ничего не скачивает и не устанавливает.
echo.
echo Вариант 1 - установить Python (права администратора не нужны):
echo   1. Откройте https://www.python.org/downloads/ и скачайте установщик для Windows.
echo   2. В установщике отметьте "Add python.exe to PATH".
echo   3. Снимите отметку "Use admin privileges when installing py.exe" - установка только для вас.
echo   4. Нажмите "Install Now", затем снова запустите START_WINDOWS.bat.
echo   Python из Microsoft Store тоже подойдёт.
echo.
echo Вариант 2 - если уже установлен Node.js: откройте командную строку в этой папке и выполните
echo   npx serve dist -l tcp://127.0.0.1:8080
echo   затем откройте в браузере http://localhost:8080/
echo   (npx при первом запуске скачает программу serve из интернета - решайте сами.)
echo.
echo Важно: прогресс хранится в браузере отдельно для каждого адреса. Открывайте сайт по тому же
echo адресу и порту, что и раньше (например, http://localhost:8080/), иначе прогресс не будет виден.
goto failed

:failed
echo.
pause
exit /b 1

:end
endlocal
