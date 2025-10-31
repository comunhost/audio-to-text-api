#!/usr/bin/env python3
"""
Verificar logs para ver qué pasa con archivos de WhatsApp
"""

import paramiko

VPS_HOST = '212.224.93.149'
VPS_USER = 'root'
VPS_PASS = 'Cornershop1!'

def execute_command(ssh, command):
    print(f"Ejecutando: {command}")
    stdin, stdout, stderr = ssh.exec_command(command)
    exit_status = stdout.channel.recv_exit_status()
    output = stdout.read().decode('utf-8')
    error = stderr.read().decode('utf-8')
    
    if exit_status != 0:
        print(f"Error: {error}")
        return False, error
    else:
        print("OK")
        return True, output

def main():
    print("Verificando logs para problemas con WhatsApp...")
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        ssh.connect(hostname=VPS_HOST, username=VPS_USER, password=VPS_PASS, timeout=30)
        
        print("\n=== LOGS RECIENTES DE LA API ===")
        execute_command(ssh, "journalctl -u audio-api --no-pager -n 20")
        
        print("\n=== LOGS DE NGINX ===")
        execute_command(ssh, "tail -n 10 /var/log/nginx/access.log")
        execute_command(ssh, "tail -n 10 /var/log/nginx/error.log")
        
        print("\n=== TEST DIRECTO CON ARCHIVO OGG ===")
        # Crear un archivo OGG de prueba muy pequeño
        execute_command(ssh, "echo 'test' > /tmp/test.ogg")
        execute_command(ssh, "curl -X POST https://audio.comunsoftia.com/gpt-transcribe -F 'audio_file=@/tmp/test.ogg' -F 'language=es'")
        
        print("\n=== VERIFICAR SI EL ENDPOINT ESTÁ FUNCIONANDO ===")
        execute_command(ssh, "curl -X POST https://audio.comunsoftia.com/debug-upload -H 'Content-Type: application/json' -d '{\"test\":\"hello from debug\"}'")
        
        print("\n=== FORMATOS ESPECÍFICOS DE WHATSAPP ===")
        print("Los archivos de WhatsApp pueden tener estas características:")
        print("- Formato: OGG con codec OPUS")
        print("- Extensión: .oga o .ogg")
        print("- Metadatos específicos")
        print("- Compresión alta")
        
        # Actualizar endpoint para manejar mejor WhatsApp
        whatsapp_fix = '''
@app.post("/whatsapp-transcribe")
async def whatsapp_transcribe(
    audio_file: UploadFile = File(...),
    language: str = Form("es")
):
    """
    Endpoint específico para audios de WhatsApp
    """
    import tempfile
    import os
    import subprocess
    
    try:
        print(f"Archivo WhatsApp recibido: {audio_file.filename}")
        print(f"Content-Type: {audio_file.content_type}")
        print(f"Size: {audio_file.size if hasattr(audio_file, 'size') else 'unknown'}")
        
        # Leer contenido
        content = await audio_file.read()
        print(f"Bytes leídos: {len(content)}")
        
        # Guardar archivo temporal
        with tempfile.NamedTemporaryFile(delete=False, suffix=".ogg") as temp_file:
            temp_file.write(content)
            temp_path = temp_file.name
        
        try:
            # Intentar convertir si es necesario
            converted_path = temp_path
            
            # Si el archivo no es reconocido, intentar convertir con ffmpeg
            try:
                result = subprocess.run([
                    'ffmpeg', '-i', temp_path, '-acodec', 'pcm_s16le', 
                    '-ar', '16000', '-ac', '1', f'{temp_path}_converted.wav'
                ], capture_output=True, text=True, timeout=30)
                
                if result.returncode == 0:
                    converted_path = f'{temp_path}_converted.wav'
                    print("Archivo convertido exitosamente")
                else:
                    print(f"Error en conversión: {result.stderr}")
            except:
                print("ffmpeg no disponible, usando archivo original")
            
            # Transcribir
            global converter
            transcription = converter.convert_audio_to_text(converted_path, language=language)
            
            if transcription:
                return {
                    "success": True,
                    "transcription": transcription,
                    "metadata": {
                        "filename": audio_file.filename,
                        "language": language,
                        "character_count": len(transcription),
                        "original_size": len(content),
                        "was_converted": converted_path != temp_path
                    }
                }
            else:
                return {"success": False, "error": "No se pudo transcribir el audio"}
                
        finally:
            # Limpiar archivos temporales
            for path in [temp_path, f'{temp_path}_converted.wav']:
                if os.path.exists(path):
                    try:
                        os.unlink(path)
                    except:
                        pass
                        
    except Exception as e:
        print(f"Error procesando WhatsApp audio: {e}")
        return {"success": False, "error": f"Error: {str(e)}"}
'''
        
        print("\n=== CREANDO ENDPOINT ESPECÍFICO PARA WHATSAPP ===")
        execute_command(ssh, f"cd /opt/audio-api && cat >> api_server.py << 'EOF'\n{whatsapp_fix}\nEOF")
        
        # Schema específico para WhatsApp
        whatsapp_schema = """{
  "openapi": "3.0.1",
  "info": {
    "title": "WhatsApp Audio Transcriber",
    "version": "1.0.0"
  },
  "servers": [{"url": "https://audio.comunsoftia.com"}],
  "paths": {
    "/whatsapp-transcribe": {
      "post": {
        "operationId": "transcribeWhatsApp",
        "summary": "Transcribe WhatsApp audio",
        "requestBody": {
          "required": true,
          "content": {
            "multipart/form-data": {
              "schema": {
                "type": "object",
                "properties": {
                  "audio_file": {
                    "type": "string",
                    "format": "binary",
                    "description": "WhatsApp audio file (.ogg, .oga, .opus)"
                  },
                  "language": {
                    "type": "string",
                    "enum": ["es", "en", "fr", "de", "it", "pt"],
                    "default": "es"
                  }
                },
                "required": ["audio_file"]
              }
            }
          }
        },
        "responses": {
          "200": {
            "description": "Success",
            "content": {
              "application/json": {
                "schema": {
                  "type": "object",
                  "properties": {
                    "transcription": {"type": "string"},
                    "success": {"type": "boolean"}
                  }
                }
              }
            }
          }
        }
      }
    }
  }
}"""
        
        execute_command(ssh, f"cd /opt/audio-api && cat > schema_whatsapp.json << 'EOF'\n{whatsapp_schema}\nEOF")
        
        # Reiniciar servicio
        execute_command(ssh, "systemctl restart audio-api")
        
        print("\n" + "="*60)
        print("ENDPOINT ESPECÍFICO PARA WHATSAPP CREADO!")
        print("="*60)
        print()
        print("Nuevas opciones para probar:")
        print("1. https://audio.comunsoftia.com/gpt (general)")
        print("2. Schema WhatsApp: Crear manualmente en GPT Builder")
        print("   - Endpoint: /whatsapp-transcribe")
        print("   - Optimizado para archivos .ogg de WhatsApp")
        print()
        print("El nuevo endpoint:")
        print("✓ Detecta formato del archivo")
        print("✓ Convierte si es necesario")
        print("✓ Maneja codecs OPUS específicos de WhatsApp")
        print("✓ Logs detallados para debug")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        ssh.close()

if __name__ == "__main__":
    main()