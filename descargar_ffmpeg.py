#!/usr/bin/env python3
"""
Descarga automática de FFmpeg
"""

import os
import urllib.request
import zipfile
import shutil
from pathlib import Path

def download_ffmpeg():
    """Descarga FFmpeg automáticamente."""
    print("Descargando FFmpeg...")
    
    # URL alternativa para Windows
    ffmpeg_url = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
    
    try:
        # Descargar
        print("Descargando archivo (puede tomar unos minutos)...")
        urllib.request.urlretrieve(ffmpeg_url, "ffmpeg.zip")
        
        print("Extrayendo...")
        with zipfile.ZipFile("ffmpeg.zip", 'r') as zip_ref:
            zip_ref.extractall("temp_ffmpeg")
        
        # Buscar ffmpeg.exe
        ffmpeg_exe = None
        for root, dirs, files in os.walk("temp_ffmpeg"):
            if "ffmpeg.exe" in files:
                ffmpeg_exe = os.path.join(root, "ffmpeg.exe")
                break
        
        if ffmpeg_exe:
            shutil.copy2(ffmpeg_exe, "ffmpeg.exe")
            print("FFmpeg instalado exitosamente!")
            
            # Limpiar
            os.remove("ffmpeg.zip")
            shutil.rmtree("temp_ffmpeg")
            return True
        else:
            print("Error: No se encontró ffmpeg.exe")
            return False
            
    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    download_ffmpeg()