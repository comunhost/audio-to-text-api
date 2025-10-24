#!/usr/bin/env python3
"""
Convertidor que funciona sin FFmpeg usando solo archivos WAV
"""

import os
import sys
import speech_recognition as sr
from pathlib import Path

def convert_audio_to_text(audio_path: str, language: str = "es"):
    """Convierte archivo WAV a texto."""
    print(f"=== CONVERTIDOR DE AUDIO A TEXTO ===")
    print(f"Archivo: {audio_path}")
    print(f"Idioma: {language}")
    print("-" * 40)
    
    if not os.path.exists(audio_path):
        print(f"Error: El archivo {audio_path} no existe")
        return None
    
    if not audio_path.lower().endswith('.wav'):
        print("Error: Este convertidor solo funciona con archivos WAV")
        print("Por favor convierte tu archivo a WAV primero")
        return None
    
    try:
        recognizer = sr.Recognizer()
        
        print("Cargando archivo de audio...")
        with sr.AudioFile(audio_path) as source:
            print("Ajustando para ruido ambiente...")
            recognizer.adjust_for_ambient_noise(source, duration=1)
            print("Grabando audio...")
            audio_data = recognizer.record(source)
        
        print("Transcribiendo con Google Speech Recognition...")
        
        # Configurar idioma
        lang_code = "es-ES" if language == "es" else f"{language}-{language.upper()}"
        
        # Transcribir
        text = recognizer.recognize_google(audio_data, language=lang_code)
        
        # Formatear básicamente
        if text:
            text = text.strip()
            if text:
                text = text[0].upper() + text[1:]
            if not text.endswith(('.', '!', '?')):
                text += '.'
        
        print("\n=== RESULTADO ===")
        print("-" * 40)
        print(text)
        print("-" * 40)
        print(f"Caracteres: {len(text)}")
        
        # Guardar en archivo
        output_file = f"{Path(audio_path).stem}_transcripcion.txt"
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(text)
        print(f"Guardado en: {output_file}")
        
        return text
        
    except sr.UnknownValueError:
        print("Error: Google Speech Recognition no pudo entender el audio")
        return None
    except sr.RequestError as e:
        print(f"Error en el servicio de Google: {e}")
        return None
    except Exception as e:
        print(f"Error: {e}")
        return None

def main():
    """Función principal."""
    if len(sys.argv) < 2:
        print("Uso: python convertir_sin_ffmpeg.py archivo.wav")
        print("Nota: Solo funciona con archivos WAV")
        sys.exit(1)
    
    audio_file = sys.argv[1]
    language = sys.argv[2] if len(sys.argv) > 2 else "es"
    
    result = convert_audio_to_text(audio_file, language)
    
    if result:
        print("\nTranscripcion completada exitosamente!")
    else:
        print("\nNo se pudo completar la transcripcion")
        sys.exit(1)

if __name__ == "__main__":
    main()