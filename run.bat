@echo off
echo Upgrading pip...
py -m pip install --upgrade pip
echo.
echo Installing dependencies...
py -m pip install -r requirements.txt
echo.
echo Starting Virtual Mouse...
py virtual_mouse.py
pause
