#!/usr/bin/env python3
"""
Convertidor manual de OGG a WAV y luego a texto
"""

import os
import sys
import subprocess
import speech_recognition as sr
from pathlib import Path

def convert_ogg_to_wav_manual(ogg_path: str, wav_path: str) -> bool:
    """Convierte OGG a WAV usando el ffmpeg local."""
    try:
        # Usar el ffmpeg.exe que descargamos
        ffmpeg_cmd = [
            os.path.abspath("ffmpeg.exe"),
            "-i", ogg_path,
            "-ar", "16000",  # 16kHz sample rate
            "-ac", "1",      # mono
            "-f", "wav",     # formato WAV
            wav_path,
            "-y"             # sobrescribir si existe
        ]
        
        print(f"Ejecutando: {' '.join(ffmpeg_cmd)}")
        
        result = subprocess.run(
            ffmpeg_cmd,
            capture_output=True,
            text=True,
            timeout=60
        )
        
        if result.returncode == 0:
            print("Conversion OGG -> WAV exitosa")
            return True
        else:
            print(f"Error en conversion: {result.stderr}")
            return False
            
    except subprocess.TimeoutExpired:
        print("Error: Timeout en la conversion")
        return False
    except Exception as e:
        print(f"Error en conversion: {e}")
        return False

def convert_audio_to_text(audio_path: str, language: str = "es"):
    """Convierte audio a texto."""
    print("=== CONVERTIDOR OGG A TEXTO ===")
    print(f"Archivo: {audio_path}")
    print("-" * 40)
    
    if not os.path.exists(audio_path):
        print(f"Error: {audio_path} no existe")
        return None
    
    # Crear archivo WAV temporal
    wav_path = audio_path + "_temp.wav"
    
    # Convertir OGG a WAV
    print("Convirtiendo OGG a WAV...")
    if not convert_ogg_to_wav_manual(audio_path, wav_path):
        return None
    
    try:
        # Verificar que el WAV se creó
        if not os.path.exists(wav_path):
            print("Error: No se pudo crear el archivo WAV")
            return None
        
        print(f"Archivo WAV creado: {wav_path}")
        
        # Transcribir con speech recognition
        recognizer = sr.Recognizer()
        
        print("Transcribiendo...")
        with sr.AudioFile(wav_path) as source:
            recognizer.adjust_for_ambient_noise(source, duration=1)
            audio_data = recognizer.record(source)
        
        # Usar Google Speech Recognition
        lang_code = "es-ES" if language == "es" else f"{language}-{language.upper()}"
        text = recognizer.recognize_google(audio_data, language=lang_code)
        
        # Formatear
        if text:
            text = text.strip()
            if text:
                text = text[0].upper() + text[1:]
            if not text.endswith(('.', '!', '?')):
                text += '.'
        
        print("\n=== TRANSCRIPCION ===")
        print("-" * 40)
        print(text)
        print("-" * 40)
        
        # Guardar
        output_file = f"{Path(audio_path).stem}_transcripcion.txt"
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(text)
        print(f"Guardado en: {output_file}")
        
        return text
        
    except sr.UnknownValueError:
        print("Error: No se pudo entender el audio")
        return None
    except sr.RequestError as e:
        print(f"Error del servicio: {e}")
        return None
    except Exception as e:
        print(f"Error: {e}")
        return None
    finally:
        # Limpiar archivo temporal
        if os.path.exists(wav_path):
            os.remove(wav_path)
            print("Archivo temporal eliminado")

def main():
    if len(sys.argv) < 2:
        print("Uso: python convertir_ogg_manual.py archivo.ogg")
        sys.exit(1)
    
    audio_file = sys.argv[1]
    result = convert_audio_to_text(audio_file)
    
    if result:
        print("\n¡Transcripcion completada!")
    else:
        print("\nNo se pudo transcribir")

if __name__ == "__main__":
    main()