#!/usr/bin/env python3
"""
Script para crear ejecutable del convertidor de audio a texto
"""

import os
import subprocess
import sys
from pathlib import Path

def crear_ejecutable():
    """Crea el ejecutable usando PyInstaller."""
    print("=" * 60)
    print("    CREADOR DE EJECUTABLE")
    print("    Convertidor de Audio a Texto")
    print("=" * 60)
    
    # Verificar que los archivos necesarios existen
    archivos_necesarios = [
        "convertidor_gui.py",
        "ffmpeg.exe"
    ]
    
    for archivo in archivos_necesarios:
        if not os.path.exists(archivo):
            print(f"❌ Error: No se encontró {archivo}")
            return False
    
    print("✅ Archivos verificados")
    
    # Comando PyInstaller
    comando = [
        "pyinstaller",
        "--onefile",                           # Un solo archivo
        "--windowed",                          # Sin consola (GUI)
        "--name=ConvertidorAudioTexto",       # Nombre del ejecutable
        "--icon=NONE",                        # Sin icono por ahora
        "--add-data", "ffmpeg.exe;.",         # Incluir FFmpeg
        "--hidden-import=speech_recognition", # Importación oculta
        "--hidden-import=pydub",              # Importación oculta
        "--hidden-import=nltk",               # Importación oculta
        "--clean",                            # Limpiar cache
        "convertidor_gui.py"                  # Archivo principal
    ]
    
    print("🔧 Comando a ejecutar:")
    print(" ".join(comando))
    print()
    
    try:
        print("🚀 Iniciando compilación...")
        print("⚠️  Esto puede tomar varios minutos...")
        print()
        
        # Ejecutar PyInstaller
        result = subprocess.run(
            comando,
            capture_output=False,  # Mostrar salida en tiempo real
            text=True
        )
        
        if result.returncode == 0:
            print()
            print("✅ EJECUTABLE CREADO EXITOSAMENTE!")
            print()
            
            # Verificar que se creó el ejecutable
            exe_path = Path("dist/ConvertidorAudioTexto.exe")
            if exe_path.exists():
                size_mb = exe_path.stat().st_size / (1024 * 1024)
                print(f"📁 Ubicación: {exe_path.absolute()}")
                print(f"📊 Tamaño: {size_mb:.1f} MB")
                print()
                print("🎉 ¡El ejecutable está listo!")
                print("   Puedes copiarlo a cualquier PC Windows")
                print("   No necesita instalaciones adicionales")
                return True
            else:
                print("❌ Error: El ejecutable no se encontró en dist/")
                return False
        else:
            print(f"❌ Error en la compilación (código: {result.returncode})")
            return False
            
    except Exception as e:
        print(f"❌ Error durante la compilación: {e}")
        return False

def main():
    """Función principal."""
    print("Creando ejecutable standalone...")
    print()
    
    if crear_ejecutable():
        print()
        print("=" * 60)
        print("INSTRUCCIONES DE USO:")
        print("=" * 60)
        print("1. El archivo .exe está en la carpeta 'dist'")
        print("2. Copia ConvertidorAudioTexto.exe a cualquier PC")
        print("3. Ejecuta con doble clic - ¡no necesita instalación!")
        print("4. Funciona en cualquier Windows (32 o 64 bits)")
        print()
        input("Presiona Enter para continuar...")
    else:
        print()
        print("❌ No se pudo crear el ejecutable")
        input("Presiona Enter para continuar...")

if __name__ == "__main__":
    main()