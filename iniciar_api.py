#!/usr/bin/env python3
"""
Iniciador del Servidor API para GPT
===================================

Script para iniciar el servidor de la API de forma sencilla
con configuración optimizada para producción.

Autor: Audio to Text API
Fecha: 2025
"""

import os
import sys
import argparse
import subprocess
from pathlib import Path

def check_dependencies():
    """Verificar que todas las dependencias estén instaladas."""
    required_packages = [
        'fastapi',
        'uvicorn',
        'SpeechRecognition',
        'pydub',
        'nltk'
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package.lower().replace('-', '_'))
        except ImportError:
            missing.append(package)
    
    if missing:
        print("❌ Dependencias faltantes:")
        for pkg in missing:
            print(f"   - {pkg}")
        print("\n💡 Ejecuta: python -m pip install -r requirements.txt")
        return False
    
    return True

def check_ffmpeg():
    """Verificar que FFmpeg esté disponible."""
    try:
        subprocess.run(['ffmpeg', '-version'], 
                      capture_output=True, check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        # Verificar si está en el directorio local
        local_ffmpeg = Path('ffmpeg.exe')
        if local_ffmpeg.exists():
            return True
        return False

def start_api_server(host="localhost", port=8000, workers=1, production=False):
    """Iniciar servidor de la API."""
    
    print("🚀 Iniciando API Conversor Audio a Texto")
    print("=" * 50)
    
    # Verificar dependencias
    print("🔍 Verificando dependencias...")
    if not check_dependencies():
        sys.exit(1)
    print("✅ Dependencias verificadas")
    
    # Verificar FFmpeg
    print("🔍 Verificando FFmpeg...")
    if not check_ffmpeg():
        print("⚠️  FFmpeg no encontrado en PATH")
        print("   Verificando archivo local...")
        if Path('ffmpeg.exe').exists():
            print("✅ FFmpeg local encontrado")
        else:
            print("❌ FFmpeg requerido para conversión de audio")
            print("💡 Descarga desde: https://ffmpeg.org/download.html")
            response = input("¿Continuar sin FFmpeg? (y/N): ")
            if response.lower() != 'y':
                sys.exit(1)
    else:
        print("✅ FFmpeg verificado")
    
    print(f"🌐 Servidor: http://{host}:{port}")
    print(f"📚 Documentación: http://{host}:{port}/docs")
    print(f"🔧 Modo: {'Producción' if production else 'Desarrollo'}")
    print("-" * 50)
    
    # Construir comando uvicorn
    cmd = [
        sys.executable, "-m", "uvicorn",
        "api_server:app",
        "--host", host,
        "--port", str(port)
    ]
    
    if production:
        cmd.extend(["--workers", str(workers)])
    else:
        cmd.extend(["--reload"])
    
    try:
        # Iniciar servidor
        subprocess.run(cmd)
    except KeyboardInterrupt:
        print("\n\n🛑 Servidor detenido por el usuario")
    except Exception as e:
        print(f"\n❌ Error al iniciar servidor: {e}")
        sys.exit(1)

def main():
    """Función principal."""
    parser = argparse.ArgumentParser(
        description="Iniciador del servidor API para conversor de audio a texto",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos de uso:
  python iniciar_api.py                    # Desarrollo local
  python iniciar_api.py --host 0.0.0.0    # Acceso desde red local
  python iniciar_api.py --production       # Modo producción
  python iniciar_api.py --port 9000        # Puerto personalizado
        """
    )
    
    parser.add_argument(
        "--host",
        default="localhost",
        help="Dirección IP del servidor (default: localhost)"
    )
    
    parser.add_argument(
        "--port", "-p",
        type=int,
        default=8000,
        help="Puerto del servidor (default: 8000)"
    )
    
    parser.add_argument(
        "--workers", "-w",
        type=int,
        default=1,
        help="Número de workers para producción (default: 1)"
    )
    
    parser.add_argument(
        "--production",
        action="store_true",
        help="Iniciar en modo producción (sin auto-reload)"
    )
    
    args = parser.parse_args()
    
    # Iniciar servidor
    start_api_server(
        host=args.host,
        port=args.port,
        workers=args.workers,
        production=args.production
    )

if __name__ == "__main__":
    main()