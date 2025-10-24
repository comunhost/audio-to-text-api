#!/usr/bin/env python3
"""
Conversor Profesional de Audio a Texto
======================================

Este script convierte archivos de audio de WhatsApp (y otros formatos) 
a texto usando speech_recognition con formateo profesional.

Autor: Audio to Text Converter
Fecha: 2025
"""

import os
import sys
import argparse
import re
from pathlib import Path
from typing import Optional, List
import speech_recognition as sr
from pydub import AudioSegment
import nltk
from nltk.tokenize import sent_tokenize
import warnings

# Suprimir warnings
warnings.filterwarnings("ignore")

class AudioToTextConverter:
    """Clase principal para convertir audio a texto con formateo profesional."""
    
    def __init__(self, engine: str = "google"):
        """
        Inicializa el convertidor.
        
        Args:
            engine: Motor de reconocimiento ("google", "sphinx", "wit")
        """
        self.engine = engine
        self.recognizer = sr.Recognizer()
        self._setup_nltk()
        print(f"🔄 Inicializando reconocedor de voz ({self.engine})...")
        print("✅ Reconocedor listo")
    
    def _setup_recognizer(self):
        """Configura el reconocedor de voz."""
        self.recognizer.energy_threshold = 300
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 0.8
    
    def _setup_nltk(self):
        """Configura NLTK para el procesamiento de texto."""
        try:
            nltk.data.find('tokenizers/punkt')
        except LookupError:
            print("📦 Descargando recursos de NLTK...")
            nltk.download('punkt', quiet=True)
    
    def _convert_audio_format(self, input_path: str, output_path: str) -> bool:
        """
        Convierte el audio a formato WAV si es necesario.
        
        Args:
            input_path: Ruta del archivo de entrada
            output_path: Ruta del archivo de salida
            
        Returns:
            True si la conversión fue exitosa
        """
        try:
            audio = AudioSegment.from_file(input_path)
            # Convertir a mono y 16kHz para mejor rendimiento
            audio = audio.set_channels(1).set_frame_rate(16000)
            audio.export(output_path, format="wav")
            return True
        except Exception as e:
            print(f"❌ Error al convertir audio: {e}")
            return False
    
    def _format_text(self, text: str) -> str:
        """
        Aplica formateo profesional al texto transcrito.
        
        Args:
            text: Texto sin formatear
            
        Returns:
            Texto formateado profesionalmente
        """
        if not text.strip():
            return ""
        
        # Limpiar texto básico
        text = text.strip()
        
        # Dividir en oraciones
        try:
            sentences = sent_tokenize(text)
        except:
            # Fallback si NLTK falla
            sentences = re.split(r'[.!?]+', text)
        
        formatted_sentences = []
        
        for sentence in sentences:
            if not sentence.strip():
                continue
                
            # Limpiar espacios múltiples
            sentence = re.sub(r'\s+', ' ', sentence.strip())
            
            # Capitalizar primera letra
            if sentence:
                sentence = sentence[0].upper() + sentence[1:]
                
                # Agregar punto final si no tiene puntuación
                if not sentence.endswith(('.', '!', '?', ':')):
                    sentence += '.'
                
                formatted_sentences.append(sentence)
        
        # Unir oraciones con espacios apropiados
        formatted_text = ' '.join(formatted_sentences)
        
        # Ajustes finales
        formatted_text = self._apply_final_formatting(formatted_text)
        
        return formatted_text
    
    def _apply_final_formatting(self, text: str) -> str:
        """Aplica ajustes finales de formateo."""
        # Corregir espacios antes de puntuación
        text = re.sub(r'\s+([.!?,:;])', r'\1', text)
        
        # Asegurar espacio después de puntuación
        text = re.sub(r'([.!?])([A-Za-z])', r'\1 \2', text)
        
        # Capitalizar después de punto
        text = re.sub(r'(\.)(\s+)([a-z])', lambda m: m.group(1) + m.group(2) + m.group(3).upper(), text)
        
        # Limpiar espacios múltiples
        text = re.sub(r'\s+', ' ', text)
        
        return text.strip()
    
    def convert_audio_to_text(self, audio_path: str, language: str = "es") -> Optional[str]:
        """
        Convierte un archivo de audio a texto.
        
        Args:
            audio_path: Ruta del archivo de audio
            language: Código de idioma (es, en, etc.)
            
        Returns:
            Texto transcrito y formateado, o None si hay error
        """
        if not os.path.exists(audio_path):
            print(f"❌ El archivo {audio_path} no existe")
            return None
        
        print(f"🎵 Procesando archivo: {Path(audio_path).name}")
        
        # Preparar archivo temporal WAV
        temp_wav = audio_path + "_temp.wav"
        print("🔄 Convirtiendo formato de audio...")
        if not self._convert_audio_format(audio_path, temp_wav):
            return None
        
        try:
            # Cargar audio con speech_recognition
            print("🎤 Transcribiendo audio...")
            with sr.AudioFile(temp_wav) as source:
                # Ajustar para ruido ambiente
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                # Grabar el audio
                audio_data = self.recognizer.record(source)
            
            # Transcribir según el motor seleccionado
            if self.engine == "google":
                # Usar Google Speech Recognition (gratis)
                lang_code = "es-ES" if language == "es" else f"{language}-{language.upper()}"
                raw_text = self.recognizer.recognize_google(audio_data, language=lang_code)
            else:
                # Usar CMU Sphinx (offline)
                raw_text = self.recognizer.recognize_sphinx(audio_data)
            
            # Formatear texto
            print("✨ Aplicando formateo profesional...")
            formatted_text = self._format_text(raw_text)
            
            print("✅ Transcripción completada")
            return formatted_text
            
        except sr.UnknownValueError:
            print("❌ No se pudo entender el audio")
            return None
        except sr.RequestError as e:
            print(f"❌ Error en el servicio de reconocimiento: {e}")
            return None
        except Exception as e:
            print(f"❌ Error durante la transcripción: {e}")
            return None
            
        finally:
            # Limpiar archivo temporal
            if os.path.exists(temp_wav):
                os.remove(temp_wav)
    
    def save_transcription(self, text: str, output_path: str):
        """
        Guarda la transcripción en un archivo.
        
        Args:
            text: Texto a guardar
            output_path: Ruta del archivo de salida
        """
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(text)
            print(f"💾 Transcripción guardada en: {output_path}")
        except Exception as e:
            print(f"❌ Error al guardar archivo: {e}")


def main():
    """Función principal del script."""
    parser = argparse.ArgumentParser(
        description="Convierte archivos de audio de WhatsApp a texto con formateo profesional",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos de uso:
  python audio_to_text.py audio.ogg
  python audio_to_text.py audio.mp3 --output transcripcion.txt
  python audio_to_text.py audio.wav --language en --model small
        """
    )
    
    parser.add_argument(
        "audio_file",
        help="Archivo de audio a convertir (soporta .ogg, .mp3, .wav, .m4a, etc.)"
    )
    
    parser.add_argument(
        "--output", "-o",
        help="Archivo de salida para la transcripción (por defecto: nombre_audio_transcripcion.txt)"
    )
    
    parser.add_argument(
        "--language", "-l",
        default="es",
        help="Idioma del audio (por defecto: es para español)"
    )
    
    parser.add_argument(
        "--engine", "-e",
        default="google",
        choices=["google", "sphinx"],
        help="Motor de reconocimiento (por defecto: google)"
    )
    
    args = parser.parse_args()
    
    # Verificar archivo de entrada
    if not os.path.exists(args.audio_file):
        print(f"❌ Error: El archivo '{args.audio_file}' no existe")
        sys.exit(1)
    
    # Preparar archivo de salida
    if args.output:
        output_file = args.output
    else:
        base_name = Path(args.audio_file).stem
        output_file = f"{base_name}_transcripcion.txt"
    
    print("🎯 Iniciando conversión de audio a texto")
    print(f"📁 Archivo: {args.audio_file}")
    print(f"🌐 Idioma: {args.language}")
    print(f"🤖 Motor: {args.engine}")
    print("-" * 50)
    
    # Crear convertidor y procesar
    converter = AudioToTextConverter(engine=args.engine)
    
    # Convertir audio a texto
    transcribed_text = converter.convert_audio_to_text(
        args.audio_file, 
        language=args.language
    )
    
    if transcribed_text:
        # Mostrar resultado
        print("\n📝 TRANSCRIPCIÓN:")
        print("-" * 50)
        print(transcribed_text)
        print("-" * 50)
        
        # Guardar archivo
        converter.save_transcription(transcribed_text, output_file)
        
        print(f"\n🎉 ¡Proceso completado exitosamente!")
        print(f"📊 Caracteres transcritos: {len(transcribed_text)}")
        
    else:
        print("\n❌ No se pudo transcribir el audio")
        sys.exit(1)


if __name__ == "__main__":
    main()