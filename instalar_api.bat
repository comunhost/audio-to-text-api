@echo off
echo ========================================
echo  Instalador API Audio a Texto para GPT
echo ========================================
echo.

echo [1/4] Verificando Python...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python no encontrado. Instala Python 3.8+ desde python.org
    pause
    exit /b 1
)
echo ✅ Python detectado

echo.
echo [2/4] Actualizando pip...
python -m pip install --upgrade pip

echo.
echo [3/4] Instalando dependencias de la API...
python -m pip install -r requirements.txt

echo.
echo [4/4] Descargando recursos de NLTK...
python -c "import nltk; nltk.download('punkt', quiet=True)"

echo.
echo ========================================
echo  ✅ Instalación de API completada
echo ========================================
echo.
echo Para iniciar el servidor de la API:
echo   python iniciar_api.py
echo.
echo Para documentación: http://localhost:8000/docs
echo.
pause