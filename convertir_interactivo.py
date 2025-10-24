#!/usr/bin/env python3
"""
Convertidor interactivo de audio a texto
"""

import os
import subprocess
import speech_recognition as sr
from pathlib import Path

def listar_archivos_audio():
    """Lista todos los archivos de audio en la carpeta actual."""
    extensiones = ['.ogg', '.mp3', '.wav', '.m4a']
    archivos = []
    
    for archivo in os.listdir('.'):
        if any(archivo.lower().endswith(ext) for ext in extensiones):
            archivos.append(archivo)
    
    return archivos

def convert_ogg_to_wav(ogg_path: str, wav_path: str) -> bool:
    """Convierte audio a WAV."""
    try:
        ffmpeg_cmd = [
            os.path.abspath("ffmpeg.exe"),
            "-i", ogg_path,
            "-ar", "16000",
            "-ac", "1", 
            "-f", "wav",
            wav_path,
            "-y"
        ]
        
        result = subprocess.run(ffmpeg_cmd, capture_output=True, timeout=60)
        return result.returncode == 0
        
    except Exception as e:
        print(f"Error en conversion: {e}")
        return False

def transcribir_audio(audio_path: str, language: str = "es"):
    """Transcribe el audio a texto."""
    wav_path = audio_path + "_temp.wav"
    
    try:
        # Convertir a WAV
        print("Convirtiendo audio...")
        if not convert_ogg_to_wav(audio_path, wav_path):
            print("Error al convertir audio")
            return None
        
        # Transcribir
        print("Transcribiendo...")
        recognizer = sr.Recognizer()
        
        with sr.AudioFile(wav_path) as source:
            recognizer.adjust_for_ambient_noise(source, duration=1)
            audio_data = recognizer.record(source)
        
        lang_code = "es-ES" if language == "es" else f"{language}-{language.upper()}"
        text = recognizer.recognize_google(audio_data, language=lang_code)
        
        # Formatear
        if text:
            text = text.strip()
            if text:
                text = text[0].upper() + text[1:]
            if not text.endswith(('.', '!', '?')):
                text += '.'
        
        return text
        
    except sr.UnknownValueError:
        print("No se pudo entender el audio")
        return None
    except sr.RequestError as e:
        print(f"Error del servicio: {e}")
        return None
    except Exception as e:
        print(f"Error: {e}")
        return None
    finally:
        if os.path.exists(wav_path):
            os.remove(wav_path)

def main():
    """Función principal interactiva."""
    print("=" * 50)
    print("    CONVERTIDOR DE AUDIO A TEXTO")
    print("=" * 50)
    
    # Buscar archivos
    archivos = listar_archivos_audio()
    
    if not archivos:
        print("No se encontraron archivos de audio en esta carpeta.")
        print("Formatos soportados: .ogg, .mp3, .wav, .m4a")
        input("Presiona Enter para salir...")
        return
    
    print(f"Se encontraron {len(archivos)} archivo(s) de audio:")
    print()
    
    for i, archivo in enumerate(archivos, 1):
        print(f"  {i}. {archivo}")
    
    print()
    
    # Seleccionar archivo
    while True:
        try:
            seleccion = input(f"Selecciona un archivo (1-{len(archivos)}) o 'q' para salir: ").strip()
            
            if seleccion.lower() == 'q':
                print("Saliendo...")
                return
            
            indice = int(seleccion) - 1
            if 0 <= indice < len(archivos):
                archivo_seleccionado = archivos[indice]
                break
            else:
                print("Numero invalido. Intenta de nuevo.")
                
        except ValueError:
            print("Entrada invalida. Usa un numero o 'q'.")
    
    print(f"\nArchivo seleccionado: {archivo_seleccionado}")
    
    # Seleccionar idioma
    idioma = input("Idioma (es/en) [es]: ").strip().lower()
    if not idioma:
        idioma = "es"
    
    print("\n" + "=" * 50)
    print("PROCESANDO...")
    print("=" * 50)
    
    # Transcribir
    resultado = transcribir_audio(archivo_seleccionado, idioma)
    
    if resultado:
        print("\n" + "=" * 50)
        print("TRANSCRIPCION:")
        print("=" * 50)
        print(resultado)
        print("=" * 50)
        print(f"Caracteres: {len(resultado)}")
        
        # Guardar
        nombre_salida = f"{Path(archivo_seleccionado).stem}_transcripcion.txt"
        with open(nombre_salida, 'w', encoding='utf-8') as f:
            f.write(resultado)
        
        print(f"Guardado en: {nombre_salida}")
        print("\n¡Transcripcion completada!")
        
    else:
        print("\nError: No se pudo transcribir el audio")
    
    input("\nPresiona Enter para salir...")

if __name__ == "__main__":
    main()