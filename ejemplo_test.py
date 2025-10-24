#!/usr/bin/env python3
"""
Ejemplo simple para probar el convertidor de audio a texto
"""

import os
import sys
from audio_to_text import AudioToTextConverter

def test_converter():
    """Prueba básica del convertidor."""
    print("🧪 PRUEBA DEL CONVERTIDOR DE AUDIO A TEXTO")
    print("=" * 50)
    
    # Crear convertidor
    converter = AudioToTextConverter(engine="google")
    
    # Buscar archivos de audio en el directorio actual
    audio_files = []
    for ext in ['.ogg', '.mp3', '.wav', '.m4a']:
        for file in os.listdir('.'):
            if file.lower().endswith(ext):
                audio_files.append(file)
    
    if not audio_files:
        print("❌ No se encontraron archivos de audio en el directorio")
        print("📝 Formatos soportados: .ogg, .mp3, .wav, .m4a")
        print("💡 Coloca un archivo de audio en esta carpeta y vuelve a ejecutar")
        return
    
    print(f"📁 Archivos de audio encontrados: {len(audio_files)}")
    for i, file in enumerate(audio_files, 1):
        print(f"  {i}. {file}")
    
    # Usar el primer archivo encontrado
    test_file = audio_files[0]
    print(f"\n🎵 Probando con: {test_file}")
    
    # Convertir
    result = converter.convert_audio_to_text(test_file, language="es")
    
    if result:
        print(f"\n✅ RESULTADO:")
        print("-" * 30)
        print(result)
        print("-" * 30)
        print(f"📊 Caracteres: {len(result)}")
        
        # Guardar resultado
        output_file = f"test_transcripcion.txt"
        converter.save_transcription(result, output_file)
        
    else:
        print("❌ No se pudo transcribir el audio")

if __name__ == "__main__":
    test_converter()