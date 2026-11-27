@echo off
chcp 65001 >NUL
cd /d "%~dp0"
where py >NUL 2>&1 && (set "PY=py -3") || (set "PY=python")
%PY% -c "import serial, numpy, PySide6, pyqtgraph" 2>NUL || (
  echo Instalando bibliotecas necesarias, solo la primera vez...
  %PY% -m pip install pyserial numpy PySide6 pyqtgraph
)
%PY% spectrum_analyzer.py
if errorlevel 1 pause
