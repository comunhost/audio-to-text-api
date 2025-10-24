#!/usr/bin/env python3
"""
Instalador automático de FFmpeg para Windows
"""

import os
import sys
import urllib.request
import zipfile
import shutil
from pathlib import Path

def download_ffmpeg():
    """Descarga e instala FFmpeg automáticamente."""
    print("Descargando FFmpeg...")
    
    # URL de FFmpeg para Windows (versión estática)
    ffmpeg_url = "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win32-gpl.zip"
    
    # Directorio donde instalar FFmpeg
    ffmpeg_dir = Path("ffmpeg")
    
    try:
        # Crear directorio si no existe
        if not ffmpeg_dir.exists():
            ffmpeg_dir.mkdir()
        
        # Descargar archivo
        zip_path = "ffmpeg.zip"
        print("Descargando archivo...")
        urllib.request.urlretrieve(ffmpeg_url, zip_path)
        
        print("Extrayendo archivos...")
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(ffmpeg_dir)
        
        # Buscar el ejecutable ffmpeg.exe
        ffmpeg_exe = None
        for root, dirs, files in os.walk(ffmpeg_dir):
            if "ffmpeg.exe" in files:
                ffmpeg_exe = os.path.join(root, "ffmpeg.exe")
                break
        
        if ffmpeg_exe:
            # Copiar ffmpeg.exe al directorio actual
            shutil.copy2(ffmpeg_exe, "ffmpeg.exe")
            print(f"FFmpeg instalado exitosamente!")
            print(f"Ejecutable copiado a: {os.path.abspath('ffmpeg.exe')}")
            
            # Limpiar archivos temporales
            os.remove(zip_path)
            shutil.rmtree(ffmpeg_dir)
            
            return True
        else:
            print("Error: No se encontró ffmpeg.exe en el archivo descargado")
            return False
            
    except Exception as e:
        print(f"Error al descargar FFmpeg: {e}")
        return False

def check_ffmpeg():
    """Verifica si FFmpeg está disponible."""
    # Verificar si ffmpeg.exe está en el directorio actual
    if os.path.exists("ffmpeg.exe"):
        print("FFmpeg encontrado en el directorio actual")
        return True
    
    # Verificar si ffmpeg está en PATH
    try:
        import subprocess
        result = subprocess.run(["ffmpeg", "-version"], 
                              capture_output=True, 
                              timeout=5)
        if result.returncode == 0:
            print("FFmpeg encontrado en PATH del sistema")
            return True
    except:
        pass
    
    print("FFmpeg no encontrado")
    return False

def main():
    print("=== INSTALADOR DE FFMPEG ===")
    print()
    
    if check_ffmpeg():
        print("FFmpeg ya está disponible. No es necesario instalarlo.")
        return
    
    print("FFmpeg es necesario para convertir archivos de audio.")
    print("¿Desea descargarlo automáticamente? (s/n): ", end="")
    
    response = input().lower().strip()
    if response in ['s', 'si', 'y', 'yes']:
        if download_ffmpeg():
            print("\n¡Instalación completada!")
            print("Ahora puedes usar el convertidor de audio.")
        else:
            print("\nError en la instalación.")
            print("Puedes descargar FFmpeg manualmente de:")
            print("https://ffmpeg.org/download.html")
    else:
        print("Instalación cancelada.")
        print("Puedes descargar FFmpeg manualmente de:")
        print("https://ffmpeg.org/download.html")

if __name__ == "__main__":
    main()