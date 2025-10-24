@echo off
echo ========================================
echo  INSTALADOR DE DEPENDENCIAS
echo  Audio to Text Converter
echo ========================================
echo.

echo Instalando dependencias de Python...
pip install -r requirements.txt

echo.
echo Instalando FFmpeg (necesario para audio)...
echo IMPORTANTE: Si FFmpeg no está instalado, descárgalo de:
echo https://ffmpeg.org/download.html
echo.

echo ========================================
echo ¡Instalación completada!
echo.
echo Para usar el script:
echo python audio_to_text.py tu_audio.ogg
echo ========================================
pause