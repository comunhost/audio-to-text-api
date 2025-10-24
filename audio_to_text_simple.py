#!/usr/bin/env python3
"""
Conversor Simple de Audio a Texto
=================================

Versión simplificada sin emojis para Windows
"""

import os
import sys
import argparse
import re
from pathlib import Path
from typing import Optional
import speech_recognition as sr
from pydub import AudioSegment
from pydub.utils import which
import warnings

warnings.filterwarnings("ignore")

class AudioToTextConverter:
    """Convertidor de audio a texto simplificado."""
    
    def __init__(self, engine: str = "google"):
        self.engine = engine
        self.recognizer = sr.Recognizer()
        
        # Configurar FFmpeg local si existe
        if os.path.exists("ffmpeg.exe"):
            AudioSegment.converter = os.path.abspath("ffmpeg.exe")
            AudioSegment.ffmpeg = os.path.abspath("ffmpeg.exe")
            AudioSegment.ffprobe = os.path.abspath("ffmpeg.exe")
        
        print(f"Inicializando reconocedor ({self.engine})...")
        print("Reconocedor listo.")
    
    def _convert_audio_format(self, input_path: str, output_path: str) -> bool:
        """Convierte audio a WAV."""
        try:
            print("Convirtiendo formato de audio...")
            audio = AudioSegment.from_file(input_path)
            audio = audio.set_channels(1).set_frame_rate(16000)
            audio.export(output_path, format="wav")
            return True
        except Exception as e:
            print(f"Error al convertir audio: {e}")
            return False
    
    def _format_text(self, text: str) -> str:
        """Formatea el texto profesionalmente."""
        if not text.strip():
            return ""
        
        # Limpiar y capitalizar
        text = text.strip()
        if text:
            text = text[0].upper() + text[1:]
        
        # Agregar punto final si no tiene
        if text and not text.endswith(('.', '!', '?')):
            text += '.'
        
        # Limpiar espacios múltiples
        text = re.sub(r'\s+', ' ', text)
        
        return text.strip()
    
    def convert_audio_to_text(self, audio_path: str, language: str = "es") -> Optional[str]:
        """Convierte audio a texto."""
        if not os.path.exists(audio_path):
            print(f"Error: El archivo {audio_path} no existe")
            return None
        
        print(f"Procesando: {Path(audio_path).name}")
        
        # Crear archivo temporal WAV
        temp_wav = audio_path + "_temp.wav"
        if not self._convert_audio_format(audio_path, temp_wav):
            return None
        
        try:
            print("Transcribiendo audio...")
            with sr.AudioFile(temp_wav) as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                audio_data = self.recognizer.record(source)
            
            # Transcribir
            if self.engine == "google":
                lang_code = "es-ES" if language == "es" else f"{language}-{language.upper()}"
                raw_text = self.recognizer.recognize_google(audio_data, language=lang_code)
            else:
                raw_text = self.recognizer.recognize_sphinx(audio_data)
            
            # Formatear
            print("Formateando texto...")
            formatted_text = self._format_text(raw_text)
            
            print("Transcripcion completada!")
            return formatted_text
            
        except sr.UnknownValueError:
            print("Error: No se pudo entender el audio")
            return None
        except sr.RequestError as e:
            print(f"Error en el servicio: {e}")
            return None
        except Exception as e:
            print(f"Error: {e}")
            return None
        finally:
            if os.path.exists(temp_wav):
                os.remove(temp_wav)
    
    def save_transcription(self, text: str, output_path: str):
        """Guarda la transcripción."""
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(text)
            print(f"Guardado en: {output_path}")
        except Exception as e:
            print(f"Error al guardar: {e}")

def main():
    parser = argparse.ArgumentParser(description="Convertir audio a texto")
    parser.add_argument("audio_file", help="Archivo de audio")
    parser.add_argument("--output", "-o", help="Archivo de salida")
    parser.add_argument("--language", "-l", default="es", help="Idioma (es, en, etc)")
    parser.add_argument("--engine", "-e", default="google", choices=["google", "sphinx"], help="Motor")
    
    args = parser.parse_args()
    
    if not os.path.exists(args.audio_file):
        print(f"Error: '{args.audio_file}' no existe")
        sys.exit(1)
    
    if args.output:
        output_file = args.output
    else:
        base_name = Path(args.audio_file).stem
        output_file = f"{base_name}_transcripcion.txt"
    
    print("=== CONVERTIDOR DE AUDIO A TEXTO ===")
    print(f"Archivo: {args.audio_file}")
    print(f"Idioma: {args.language}")
    print(f"Motor: {args.engine}")
    print("-" * 40)
    
    converter = AudioToTextConverter(engine=args.engine)
    
    transcribed_text = converter.convert_audio_to_text(args.audio_file, language=args.language)
    
    if transcribed_text:
        print("\n=== TRANSCRIPCION ===")
        print("-" * 40)
        print(transcribed_text)
        print("-" * 40)
        print(f"Caracteres: {len(transcribed_text)}")
        
        converter.save_transcription(transcribed_text, output_file)
        print(f"\nProceso completado exitosamente!")
        
    else:
        print("No se pudo transcribir el audio")
        sys.exit(1)

if __name__ == "__main__":
    main()