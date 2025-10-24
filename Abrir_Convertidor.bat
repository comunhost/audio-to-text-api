@echo off
title Convertidor de Audio a Texto
echo.
echo ========================================
echo    CONVERTIDOR DE AUDIO A TEXTO
echo ========================================
echo.
echo Abriendo interfaz grafica...
echo.

python convertidor_gui.py

if errorlevel 1 (
    echo.
    echo Error al ejecutar el programa.
    echo Verifica que Python este instalado.
    pause
)